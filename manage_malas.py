# manage_malas.py - Gerenciador específico para QR Codes de malas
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
        """Gera um hash único baseado nos dados do passageiro"""
        texto_base = f"{dados_passageiro.get('nome', '')}_{dados_passageiro.get('cpf', '')}_{datetime.now().isoformat()}"
        hash_obj = hashlib.sha256(texto_base.encode())
        return hash_obj.hexdigest()[:12]
    
    def processar_excel_malas(self, excel_filepath):
        """Processa arquivo Excel com dados das malas"""
        try:
            df = pd.read_excel(excel_filepath)
            
            if df.empty:
                return None
            
            dados_malas = []
            for _, row in df.iterrows():
                mala_info = {
                    "tipo": "registro_mala",
                    "versao": "1.0",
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
            
            return json.dumps(dados_malas, ensure_ascii=False, indent=2)
            
        except Exception as e:
            print(f"Erro ao processar Excel: {e}")
            return None
    
    def processar_mala_individual(self, dados_formulario):
        """Processa dados de uma mala individual via formulário"""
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
                    "marca": dados_formulario.get('marca', 'Não informada'),
                    "tipo": dados_formulario.get('tipo_mala', 'Não informado'),
                    "defeito_principal": dados_formulario.get('defeito', ''),
                    "nivel_dano": dados_formulario.get('nivel_dano', 'moderado')
                },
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
        """Gera QR Code com os dados da mala"""
        if not data_to_encode:
            return None, None
        
        qr = qrcode.QRCode(
            version=5,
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
        
        db_cursor.execute(
            "INSERT INTO qrcodes (id, filename, data_encoded, tipo) VALUES (?, ?, ?, ?)",
            (unique_id, filename, data_to_encode, 'mala')
        )
        
        return unique_id, filename