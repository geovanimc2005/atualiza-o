#!/bin/bash

echo "============================================================"
echo "   INSTALADOR - GERENCIADOR QR CODE MALAS"
echo "============================================================"
echo ""

# Verifica Python
echo "[1/4] Verificando Python..."
if command -v python3 &>/dev/null; then
    echo "OK - Python encontrado!"
else
    echo "ERRO: Python 3 não encontrado!"
    exit 1
fi

# Instala dependências
echo ""
echo "[2/4] Instalando dependências..."
python3 -m pip install --upgrade pip
python3 -m pip install flask flask-cors pandas qrcode Pillow openpyxl pyinstaller

# Gera executável
echo ""
echo "[3/4] Gerando executável..."
python3 build_exe.py

echo ""
echo "[4/4] Finalizando..."
echo ""
echo "============================================================"
echo "   INSTALAÇÃO CONCLUÍDA!"
echo "============================================================"
echo ""
echo "Executável gerado em: dist/GerenciadorQRCode_Malas"

# Torna executável
chmod +x dist/GerenciadorQRCode_Malas 2>/dev/null

echo ""
echo "Deseja executar agora? (s/N)"
read -r run_now

if [[ "$run_now" =~ ^[Ss]$ ]]; then
    ./dist/GerenciadorQRCode_Malas &
fi