# <-- Importação CORRETA: PilImage
# Para IDs únicos para os QR Codes
# Importar sqlite3 para o tipo de retorno do cursor (se necessário, mas já vem no flask)
# manage_malas.py - Versão melhorada para sistema de malas
import os
import json
import hashlib
import pandas as pd
import qrcode
from qrcode.image.pil import PilImage
import uuid
from datetime import datetime

class MalaQRCodeManager:
    def __init__(self):
        self.qrcodes_folder = "qrcodes_generated"
        if not os.path.exists(self.qrcodes_folder):
            os.makedirs(self.qrcodes_folder)
    
    def gerar_hash_identificador(self, dados_passageiro):
        """
        Gera um hash único baseado nos dados do passageiro
        """
        # Combina dados para criar hash único
        texto_base = f"{dados_passageiro.get('nome', '')}_{dados_passageiro.get('cpf', '')}_{datetime.now().isoformat()}"
        hash_obj = hashlib.sha256(texto_base.encode())
        return hash_obj.hexdigest()[:12]  # 12 caracteres do hash
    
    def processar_excel_malas(self, excel_filepath):
        """
        Processa arquivo Excel com dados das malas
        Espera colunas: Nome_Passageiro, CPF, Numero_Mala, Cor_Mala, Defeito, Observacoes
        """
        try:
            df = pd.read_excel(excel_filepath)
            
            if df.empty:
                return None
            
            # Cria estrutura de dados enriquecida
            dados_malas = []
            for _, row in df.iterrows():
                mala_info = {
                    "tipo": "registro_mala",
                    "identificador_hash": self.gerar_hash_identificador({
                        'nome': str(row.get('Nome_Passageiro', '')),
                        'cpf': str(row.get('CPF', ''))
                    }),
                    "passageiro": {
                        "nome": str(row.get('Nome_Passageiro', 'N/A')),
                        "cpf": str(row.get('CPF', 'N/A')),
                    },
                    "mala": {
                        "numero": str(row.get('Numero_Mala', 'N/A')),
                        "cor": str(row.get('Cor_Mala', 'N/A')),
                        "defeito": str(row.get('Defeito', 'N/A')),
                        "status": "avaliada"
                    },
                    "registro": {
                        "data": datetime.now().strftime("%Y-%m-%d"),
                        "hora": datetime.now().strftime("%H:%M:%S"),
                        "tipo_ocorrencia": "mala_danificada"
                    },
                    "observacoes": str(row.get('Observacoes', ''))
                }
                dados_malas.append(mala_info)
            
            # Converte para JSON formatado
            return json.dumps(dados_malas, ensure_ascii=False, indent=2)
            
        except Exception as e:
            print(f"Erro ao processar Excel: {e}")
            return None
    
    def processar_mala_individual(self, dados_formulario):
        """
        Processa dados de uma mala individual via formulário web
        """
        try:
            mala_info = {
                "tipo": "registro_mala",
                "versao": "1.0",
                "identificador_hash": self.gerar_hash_identificador({
                    'nome': dados_formulario.get('nome', ''),
                    'cpf': dados_formulario.get('cpf', '')
                }),
                "passageiro": {
                    "nome": dados_formulario.get('nome', ''),
                    "cpf": dados_formulario.get('cpf', ''),
                    "telefone": dados_formulario.get('telefone', ''),
                    "email": dados_formulario.get('email', '')
                },
                "mala": {
                    "numero_identificacao": dados_formulario.get('numero_mala', ''),
                    "cor": dados_formulario.get('cor_mala', ''),
                    "marca": dados_formulario.get('marca', ''),
                    "tipo": dados_formulario.get('tipo_mala', ''),
                    "defeito_principal": dados_formulario.get('defeito', ''),
                    "nivel_dano": dados_formulario.get('nivel_dano', 'moderado')
                },
                "cores_disponiveis": [
                    "Preta", "Azul", "Vermelha", "Verde", "Cinza", 
                    "Marrom", "Rosa", "Roxa", "Laranja", "Branca"
                ],
                "defeitos_comuns": [
                    "Alça quebrada", "Zíper danificado", "Rodinha quebrada",
                    "Carcaça rachada", "Fechadura com defeito", "Alça telescópica travada",
                    "Tecido rasgado", "Costura solta", "Manchas", "Perda de itens"
                ],
                "registro": {
                    "data": datetime.now().strftime("%Y-%m-%d"),
                    "hora": datetime.now().strftime("%H:%M:%S"),
                    "timestamp": datetime.now().isoformat()
                },
                "observacoes": dados_formulario.get('observacoes', '')
            }
            
            return json.dumps(mala_info, ensure_ascii=False, indent=2)
            
        except Exception as e:
            print(f"Erro ao processar mala individual: {e}")
            return None
    
    def generate_and_save_qrcode(self, data_to_encode, db_cursor):
        """
        Gera QR Code com os dados da mala
        """
        if not data_to_encode:
            return None, None
        
        # Cria QR Code com mais capacidade
        qr = qrcode.QRCode(
            version=5,  # Aumentado para comportar mais dados
            error_correction=qrcode.constants.ERROR_CORRECT_M,
            box_size=10,
            border=4,
        )
        qr.add_data(data_to_encode)
        qr.make(fit=True)
        
        img = qr.make_image(fill_color="black", back_color="white", image_factory=PilImage)
        
        unique_id = str(uuid.uuid4())
        filename = f"mala_qrcode_{unique_id}.png"
        
        filepath = os.path.join(self.qrcodes_folder, filename)
        img.save(filepath)
        
        # Salva no banco de dados
        db_cursor.execute(
            "INSERT INTO qrcodes (id, filename, data_encoded) VALUES (?, ?, ?)",
            (unique_id, filename, data_to_encode)
        )
        
        return unique_id, filename
    
    # ... (manter outros métodos existentes: get_all_qrcodes, get_qrcode_by_id, delete_qrcode)
class QRCodeManager:
    def __init__(self):
        self.qrcodes_folder = "qrcodes_generated"
        if not os.path.exists(self.qrcodes_folder):
            os.makedirs(self.qrcodes_folder)

    def get_excel_data_for_qrcode(self, excel_filepath):
        """
        Lê dados de um arquivo Excel e os formata em uma string para o QR Code.
        Você pode personalizar esta função para ler colunas ou abas específicas,
        ou formatar os dados de forma diferente (JSON, CSV, etc.).
        """
        try:
            df = pd.read_excel(excel_filepath)
            data_to_encode = df.to_csv(index=False, sep=';')

            if df.empty:
                print(f"Aviso: O arquivo Excel '{excel_filepath}' está vazio.")
                return None
            
            return data_to_encode
        except Exception as e:
            print(f"Erro ao ler arquivo Excel '{excel_filepath}': {e}")
            return None

    def generate_and_save_qrcode(self, data_to_encode, db_cursor):
        """
        Gera um QR Code com base nos dados fornecidos, salva a imagem
        e registra as informações no banco de dados.
        Retorna o ID único e o nome do arquivo do QR Code gerado.
        """
        if not data_to_encode:
            print("Erro: Nenhum dado fornecido para gerar o QR Code.")
            return None, None

        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_L,
            box_size=10,
            border=4,
        )
        qr.add_data(data_to_encode)
        qr.make(fit=True)

        # <-- Uso CORRETO: PilImage
        img = qr.make_image(fill_color="black", back_color="white", image_factory=PilImage)
        
        unique_id = str(uuid.uuid4())
        filename = f"qrcode_{unique_id}.png"
        
        filepath = os.path.join(self.qrcodes_folder, filename)
        img.save(filepath)

        db_cursor.execute(
            "INSERT INTO qrcodes (id, filename, data_encoded) VALUES (?, ?, ?)",
            (unique_id, filename, data_to_encode)
        )
        return unique_id, filename

    def get_all_qrcodes(self, db_cursor):
        """Retorna todas as informações dos QR Codes registrados no banco de dados."""
        db_cursor.execute("SELECT id, filename, data_encoded, created_at FROM qrcodes ORDER BY created_at DESC")
        return db_cursor.fetchall()

    def get_qrcode_by_id(self, qrcode_id, db_cursor):
        """
        Retorna as informações de um QR Code específico pelo ID,
        incluindo os dados codificados.
        """
        # <-- Adicionado 'data_encoded' na seleção
        db_cursor.execute("SELECT id, filename, data_encoded FROM qrcodes WHERE id = ?", (qrcode_id,))
        return db_cursor.fetchone()

    def delete_qrcode(self, qrcode_id, db_cursor):
        """
        Deleta um QR Code do banco de dados e seu arquivo de imagem associado.
        Retorna True em caso de sucesso, False caso contrário.
        """
        qrcode_info = self.get_qrcode_by_id(qrcode_id, db_cursor)
        if qrcode_info:
            filename = qrcode_info['filename']
            filepath = os.path.join(self.qrcodes_folder, filename)

            if os.path.exists(filepath):
                try:
                    os.remove(filepath)
                except OSError as e:
                    print(f"Erro ao remover arquivo {filepath}: {e}")
            
            db_cursor.execute("DELETE FROM qrcodes WHERE id = ?", (qrcode_id,))
            return True
        return False