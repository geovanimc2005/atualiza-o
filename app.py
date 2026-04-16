import os
from flask import Flask, request, send_file, jsonify, g, render_template
import sqlite3
from manage import QRCodeManager
from manage_malas import MalaQRCodeManager  # Novo import

# Importe a extensão CORS
from flask_cors import CORS 

app = Flask(__name__, static_folder='.', static_url_path='') 

# --- CONFIGURAÇÃO DE CORS PARA DESENVOLVIMENTO ---
CORS(app, resources={r"/*": {"origins": "*", "allow_headers": "*", "methods": ["GET", "POST", "PUT", "DELETE", "OPTIONS"], "expose_headers": "*"}})

# Configurações de pastas e banco de dados
DATABASE = 'dados.db'
QRCODES_FOLDER = 'qrcodes_generated'
TEMP_FOLDER = 'temp'

# Inicializa os gerenciadores
manager = QRCodeManager()
mala_manager = MalaQRCodeManager()  # Novo gerenciador

# Garante que as pastas necessárias existam
if not os.path.exists(QRCODES_FOLDER):
    os.makedirs(QRCODES_FOLDER)
if not os.path.exists(TEMP_FOLDER):
    os.makedirs(TEMP_FOLDER)

# --- Gerenciamento da Conexão com o Banco de Dados ---
def get_db():
    db = getattr(g, '_database', None) 
    if db is None:
        db = g._database = sqlite3.connect(DATABASE) 
        db.row_factory = sqlite3.Row
        
        cursor = db.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS qrcodes (
                id TEXT PRIMARY KEY,
                filename TEXT NOT NULL,
                data_encoded TEXT NOT NULL,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                tipo TEXT DEFAULT 'geral'
            )
        """)
        
        # Adiciona coluna 'tipo' se não existir (para compatibilidade)
        try:
            cursor.execute("ALTER TABLE qrcodes ADD COLUMN tipo TEXT DEFAULT 'geral'")
        except:
            pass  # Coluna já existe
            
        db.commit() 
    return db

@app.teardown_appcontext
def close_connection(exception):
    db = getattr(g, '_database', None)
    if db is not None:
        db.close()

# --- Rota para servir o index.html ---
@app.route('/')
def index():
    return send_file('index.html') 

# --- Rotas da API ---

@app.route('/upload_and_generate_qr', methods=['POST'])
def upload_and_generate_qr():
    """Recebe um arquivo Excel e gera QR Code"""
    if 'excel_file' not in request.files:
        return jsonify({"error": "Nenhum arquivo Excel enviado."}), 400
    
    excel_file = request.files['excel_file']
    if excel_file.filename == '':
        return jsonify({"error": "Nome do arquivo inválido."}), 400

    if excel_file:
        temp_filepath = os.path.join(TEMP_FOLDER, excel_file.filename)
        excel_file.save(temp_filepath)

        # Verifica se é um arquivo de malas ou geral
        if 'mala' in excel_file.filename.lower():
            data_to_encode = mala_manager.processar_excel_malas(temp_filepath)
            tipo = 'mala'
        else:
            data_to_encode = manager.get_excel_data_for_qrcode(temp_filepath)
            tipo = 'geral'
        
        os.remove(temp_filepath)

        if data_to_encode:
            db_conn = get_db() 
            cursor = db_conn.cursor()
            
            if tipo == 'mala':
                qrcode_id, filename = mala_manager.generate_and_save_qrcode(data_to_encode, cursor)
            else:
                qrcode_id, filename = manager.generate_and_save_qrcode(data_to_encode, cursor)
                
            db_conn.commit() 

            if qrcode_id:
                return jsonify({
                    "message": "QR Code gerado com sucesso!",
                    "id": qrcode_id,
                    "filename": filename,
                    "qrcode_url": f"/qrcode_image/{qrcode_id}",
                    "tipo": tipo
                }), 200
            else:
                return jsonify({"error": "Falha interna ao gerar QR Code."}), 500
        else:
            return jsonify({"error": "Não foi possível extrair dados válidos do arquivo Excel."}), 400

@app.route('/register_mala_qrcode', methods=['POST'])
def register_mala_qrcode():
    """Recebe dados do formulário de mala e gera QR Code"""
    try:
        data = request.json
        
        if not data:
            return jsonify({"error": "Nenhum dado recebido"}), 400
        
        data_to_encode = mala_manager.processar_mala_individual(data)
        
        if not data_to_encode:
            return jsonify({"error": "Erro ao processar dados da mala"}), 400
        
        db_conn = get_db()
        cursor = db_conn.cursor()
        
        qrcode_id, filename = mala_manager.generate_and_save_qrcode(data_to_encode, cursor)
        
        # Atualiza o tipo para 'mala'
        cursor.execute("UPDATE qrcodes SET tipo = ? WHERE id = ?", ('mala', qrcode_id))
        db_conn.commit()
        
        if qrcode_id:
            return jsonify({
                "message": "QR Code da mala gerado com sucesso!",
                "id": qrcode_id,
                "filename": filename,
                "qrcode_url": f"/qrcode_image/{qrcode_id}"
            }), 200
        else:
            return jsonify({"error": "Falha ao gerar QR Code"}), 500
            
    except Exception as e:
        return jsonify({"error": f"Erro interno: {str(e)}"}), 500

@app.route('/list_qrcodes', methods=['GET'])
def list_qrcodes():
    """Lista todos os QR Codes gerados"""
    db_conn = get_db() 
    cursor = db_conn.cursor()
    qrcodes = manager.get_all_qrcodes(cursor) 

    qrcodes_list = []
    for qr in qrcodes: 
        qrcodes_list.append({
            "id": qr['id'],
            "filename": qr['filename'],
            "data_encoded": qr['data_encoded'],
            "created_at": qr['created_at'],
            "tipo": qr['tipo'] if 'tipo' in qr.keys() else 'geral',
            "qrcode_url": f"/qrcode_image/{qr['id']}" 
        })
    return jsonify(qrcodes_list), 200

@app.route('/qrcode_image/<qrcode_id>', methods=['GET'])
def get_qrcode_image(qrcode_id):
    """Serve a imagem de um QR Code específico"""
    db_conn = get_db() 
    cursor = db_conn.cursor()
    qrcode_info = manager.get_qrcode_by_id(qrcode_id, cursor) 

    if qrcode_info:
        filepath = os.path.join(QRCODES_FOLDER, qrcode_info['filename'])
        if os.path.exists(filepath):
            return send_file(filepath, mimetype='image/png')
        else:
            return "Arquivo QR Code não encontrado no sistema de arquivos.", 404
    return "QR Code não encontrado no banco de dados.", 404

@app.route('/delete_qrcode/<qrcode_id>', methods=['DELETE'])
def delete_qrcode_route(qrcode_id):
    """Deleta um QR Code do banco de dados e seu arquivo"""
    db_conn = get_db() 
    cursor = db_conn.cursor()
    
    if manager.delete_qrcode(qrcode_id, cursor): 
        db_conn.commit() 
        return jsonify({"message": f"QR Code {qrcode_id} deletado com sucesso."}), 200
    return jsonify({"error": f"QR Code {qrcode_id} não encontrado."}), 404

@app.route('/get_qrcode_data/<qrcode_id>', methods=['GET'])
def get_qrcode_data(qrcode_id):
    """Retorna os dados de um QR Code para edição"""
    db_conn = get_db()
    cursor = db_conn.cursor()
    qrcode_info = manager.get_qrcode_by_id(qrcode_id, cursor) 

    if qrcode_info:
        return jsonify({
            "id": qrcode_info['id'], 
            "data_encoded": qrcode_info['data_encoded'],
            "tipo": qrcode_info['tipo'] if 'tipo' in qrcode_info.keys() else 'geral'
        }), 200
    return jsonify({"error": "QR Code não encontrado."}), 404

@app.route('/update_qrcode/<qrcode_id>', methods=['POST'])
def update_qrcode(qrcode_id):
    """Atualiza os dados de um QR Code existente"""
    new_data = request.json.get('new_data_encoded')
    if not new_data:
        return jsonify({"error": "Novos dados não fornecidos."}), 400

    db_conn = get_db()
    cursor = db_conn.cursor()

    if not manager.delete_qrcode(qrcode_id, cursor):
        return jsonify({"error": "QR Code original não encontrado."}), 404
    
    # Determina qual gerenciador usar baseado no tipo de dados
    if '"tipo": "registro_mala"' in new_data:
        new_qrcode_id, new_filename = mala_manager.generate_and_save_qrcode(new_data, cursor)
        cursor.execute("UPDATE qrcodes SET tipo = ? WHERE id = ?", ('mala', new_qrcode_id))
    else:
        new_qrcode_id, new_filename = manager.generate_and_save_qrcode(new_data, cursor)
        
    db_conn.commit()

    if new_qrcode_id:
        return jsonify({
            "message": "QR Code atualizado com sucesso!",
            "old_id": qrcode_id,
            "new_id": new_qrcode_id,
            "new_filename": new_filename,
            "qrcode_url": f"/qrcode_image/{new_qrcode_id}"
        }), 200
    else:
        return jsonify({"error": "Falha ao gerar novo QR Code."}), 500

@app.route("/dados", methods=['GET'])
def get_example_data():
    """Rota de exemplo para dados do servidor"""
    dados = { 
        "mensagem": "Sistema de Gerenciamento de QR Codes para Malas",
        "versao_api": "2.0",
        "data_atual": "2026-04-16",
        "funcionalidades": [
            "Upload de Excel com dados de malas",
            "Registro individual de mala danificada",
            "Geração de QR Code com hash de identificação",
            "Rastreamento de defeitos por cor e tipo"
        ]
    }
    return jsonify(dados)

@app.route('/estatisticas', methods=['GET'])
def get_estatisticas():
    """Retorna estatísticas sobre os QR Codes gerados"""
    db_conn = get_db()
    cursor = db_conn.cursor()
    
    cursor.execute("SELECT COUNT(*) as total FROM qrcodes")
    total = cursor.fetchone()['total']
    
    cursor.execute("SELECT COUNT(*) as total_malas FROM qrcodes WHERE tipo = 'mala'")
    total_malas = cursor.fetchone()['total_malas']
    
    cursor.execute("SELECT COUNT(*) as total_geral FROM qrcodes WHERE tipo = 'geral'")
    total_geral = cursor.fetchone()['total_geral']
    
    return jsonify({
        "total_qrcodes": total,
        "total_malas": total_malas,
        "total_geral": total_geral
    }), 200

if __name__ == "__main__":
    app.run(debug=True, host='0.0.0.0', port=5000)