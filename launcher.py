# launcher.py
import os
import sys
import webbrowser
import threading
import time
from app import app

def open_browser():
    """Abre o navegador após o servidor iniciar"""
    time.sleep(1.5)
    webbrowser.open('http://localhost:5000')

def main():
    """Função principal para iniciar o servidor"""
    print("=" * 50)
    print("🔷 GERENCIADOR DE QR CODES - SISTEMA DE MALAS 🔷")
    print("=" * 50)
    print("📡 Iniciando servidor...")
    print("🌐 Acesse: http://localhost:5000")
    print("📱 Use Ctrl+C para encerrar")
    print("=" * 50)
    
    # Abre o navegador em uma thread separada
    threading.Thread(target=open_browser, daemon=True).start()
    
    # Inicia o servidor Flask
    app.run(host='0.0.0.0', port=5000, debug=False)

if __name__ == "__main__":
    main()