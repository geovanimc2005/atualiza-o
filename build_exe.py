#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script para gerar executável do sistema
"""

import os
import sys
import shutil
import subprocess
from pathlib import Path

def check_pyinstaller():
    """Verifica se PyInstaller está instalado"""
    try:
        import PyInstaller
        return True
    except ImportError:
        return False

def install_pyinstaller():
    """Instala PyInstaller"""
    print("📦 Instalando PyInstaller...")
    subprocess.run([sys.executable, "-m", "pip", "install", "pyinstaller"], check=True)

def clean_build():
    """Limpa arquivos de build anteriores"""
    print("🧹 Limpando builds anteriores...")
    for folder in ['build', 'dist', '__pycache__']:
        if os.path.exists(folder):
            shutil.rmtree(folder)
    
    for file in Path('.').glob('*.spec'):
        file.unlink()

def create_executable():
    """Cria o executável"""
    print("\n" + "="*60)
    print("🔨 GERANDO EXECUTÁVEL")
    print("="*60)
    
    # Configurações do PyInstaller
    app_name = "GerenciadorQRCode_Malas"
    main_script = "main.py"
    
    # Arquivos adicionais para incluir
    datas = [
        ('app.py', '.'),
        ('manage.py', '.'),
        ('manage_malas.py', '.'),
        ('index.html', '.'),
        ('estilos.css', '.'),
        ('script.js', '.'),
        ('dados.db', '.'),
    ]
    
    # Pastas para incluir
    folders = [
        'qrcodes_generated',
        'temp'
    ]
    
    # Cria pastas se não existirem
    for folder in folders:
        Path(folder).mkdir(exist_ok=True)
    
    # Comando do PyInstaller
    cmd = [
        sys.executable, '-m', 'PyInstaller',
        '--onefile',
        '--windowed',
        f'--name={app_name}',
        '--add-data', f'app.py{os.pathsep}.',
        '--add-data', f'manage.py{os.pathsep}.',
        '--add-data', f'manage_malas.py{os.pathsep}.',
        '--add-data', f'index.html{os.pathsep}.',
        '--add-data', f'estilos.css{os.pathsep}.',
        '--add-data', f'script.js{os.pathsep}.',
        '--hidden-import', 'flask',
        '--hidden-import', 'flask_cors',
        '--hidden-import', 'pandas',
        '--hidden-import', 'qrcode',
        '--hidden-import', 'PIL',
        '--hidden-import', 'openpyxl',
        '--collect-all', 'flask',
        '--collect-all', 'qrcode',
        main_script
    ]
    
    # Adiciona pastas
    for folder in folders:
        if os.path.exists(folder):
            cmd.extend(['--add-data', f'{folder}{os.pathsep}{folder}'])
    
    print(f"📦 Comando: {' '.join(cmd[:5])}...")
    print("⏳ Isso pode levar alguns minutos...")
    
    # Executa PyInstaller
    result = subprocess.run(cmd, capture_output=True, text=True)
    
    if result.returncode == 0:
        print("✅ Executável gerado com sucesso!")
        print(f"📍 Local: dist/{app_name}.exe")
        return True
    else:
        print("❌ Erro ao gerar executável:")
        print(result.stderr)
        return False

def create_installer():
    """Cria um instalador usando Inno Setup (Windows)"""
    if sys.platform != 'win32':
        print("ℹ️ Instalador só disponível para Windows")
        return
    
    inno_script = """
[Setup]
AppName=Gerenciador QR Code Malas
AppVersion=2.0.0
DefaultDirName={pf}\\Gerenciador QR Code Malas
DefaultGroupName=Gerenciador QR Code Malas
UninstallDisplayIcon={app}\\GerenciadorQRCode_Malas.exe
Compression=lzma2
SolidCompression=yes
OutputDir=installer
OutputBaseFilename=GerenciadorQRCode_Malas_Setup

[Files]
Source: "dist\\GerenciadorQRCode_Malas.exe"; DestDir: "{app}"
Source: "README.txt"; DestDir: "{app}"; Flags: isreadme

[Icons]
Name: "{group}\\Gerenciador QR Code Malas"; Filename: "{app}\\GerenciadorQRCode_Malas.exe"
Name: "{group}\\Desinstalar"; Filename: "{uninstallexe}"
Name: "{commondesktop}\\Gerenciador QR Code Malas"; Filename: "{app}\\GerenciadorQRCode_Malas.exe"

[Run]
Filename: "{app}\\GerenciadorQRCode_Malas.exe"; Description: "Iniciar aplicação"; Flags: postinstall nowait skipifsilent
"""
    
    with open('setup.iss', 'w', encoding='utf-8') as f:
        f.write(inno_script)
    
    print("📦 Script do Inno Setup criado: setup.iss")
    print("ℹ️ Para criar o instalador, instale o Inno Setup e compile setup.iss")

def main():
    """Função principal"""
    print("\n" + "="*60)
    print("🔨 BUILD SYSTEM - GERENCIADOR QR CODE MALAS")
    print("="*60)
    
    # Verifica PyInstaller
    if not check_pyinstaller():
        print("⚠️ PyInstaller não encontrado.")
        response = input("Deseja instalar agora? (S/n): ").strip().lower()
        if response in ['', 's', 'sim', 'y', 'yes']:
            install_pyinstaller()
        else:
            print("❌ PyInstaller é necessário para gerar o executável.")
            return
    
    # Menu de opções
    print("\nOpções de Build:")
    print("1. Gerar executável (.exe)")
    print("2. Limpar builds anteriores")
    print("3. Gerar executável + Criar script do instalador")
    print("4. Sair")
    
    option = input("\nEscolha uma opção (1-4): ").strip()
    
    if option == '1':
        if create_executable():
            print("\n✅ Build concluído com sucesso!")
            print("📁 O executável está na pasta 'dist'")
    elif option == '2':
        clean_build()
        print("✅ Builds anteriores removidos!")
    elif option == '3':
        if create_executable():
            create_installer()
            print("\n✅ Build e script do instalador criados!")
    else:
        print("Saindo...")

if __name__ == "__main__":
    main()