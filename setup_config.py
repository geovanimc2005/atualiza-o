# setup_config.py
# Configurações para o executável

APP_CONFIG = {
    "name": "Gerenciador QR Code - Malas",
    "version": "2.0.0",
    "description": "Sistema de gerenciamento de QR Codes para rastreamento de malas danificadas",
    "author": "Seu Nome",
    "url": "http://localhost:5000",
    "default_port": 5000,
    "database": "dados.db",
    "folders": ["qrcodes_generated", "temp"],
    "features": [
        "Registro de malas danificadas",
        "Geração de QR Code com hash único",
        "Upload de planilhas Excel",
        "Rastreamento por cor e tipo de defeito",
        "Interface responsiva",
        "Auto-instalação de dependências"
    ]
}