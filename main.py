#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Sistema de Gerenciamento de QR Codes para Malas
Launcher Inteligente com Auto-instalação de Dependências
"""

import os
import sys
import subprocess
import importlib.util
import time
import webbrowser
import threading
import socket
import json
from pathlib import Path

# Configurações
APP_NAME = "Gerenciador QR Codes - Malas"
APP_VERSION = "2.0.0"
REQUIRED_PACKAGES = [
    'flask',
    'flask-cors',
    'pandas',
    'qrcode',
    'Pillow',
    'openpyxl'
]

class DependencyManager:
    """Gerencia a instalação automática de dependências"""
    
    def __init__(self):
        self.pip_path = self._find_pip()
        
    def _find_pip(self):
        """Encontra o caminho do pip"""
        possible_pips = ['pip', 'pip3', 'python -m pip', 'python3 -m pip']
        
        for pip_cmd in possible_pips:
            try:
                subprocess.run(f"{pip_cmd} --version", 
                             shell=True, 
                             capture_output=True, 
                             timeout=5)
                return pip_cmd
            except:
                continue
        return 'pip'  # fallback
    
    def check_package(self, package_name):
        """Verifica se um pacote está instalado"""
        try:
            spec = importlib.util.find_spec(package_name.replace('-', '_'))
            return spec is not None
        except:
            return False
    
    def install_package(self, package_name):
        """Instala um pacote usando pip"""
        print(f"📦 Instalando {package_name}...")
        try:
            cmd = f"{self.pip_path} install --quiet {package_name}"
            result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
            
            if result.returncode == 0:
                print(f"   ✅ {package_name} instalado com sucesso!")
                return True
            else:
                print(f"   ❌ Erro ao instalar {package_name}")
                if result.stderr:
                    print(f"      Erro: {result.stderr[:200]}")
                return False
        except Exception as e:
            print(f"   ❌ Exceção ao instalar {package_name}: {str(e)}")
            return False
    
    def ensure_dependencies(self):
        """Garante que todas as dependências estejam instaladas"""
        print("\n" + "="*60)
        print("🔍 VERIFICANDO DEPENDÊNCIAS")
        print("="*60)
        
        missing_packages = []
        
        for package in REQUIRED_PACKAGES:
            if not self.check_package(package):
                missing_packages.append(package)
                print(f"❌ {package} - NÃO INSTALADO")
            else:
                print(f"✅ {package} - OK")
        
        if missing_packages:
            print(f"\n📦 {len(missing_packages)} pacote(s) precisam ser instalados.")
            response = input("Deseja instalar automaticamente? (S/n): ").strip().lower()
            
            if response in ['', 's', 'sim', 'y', 'yes']:
                print("\n🔄 Instalando pacotes...")
                success_count = 0
                
                for package in missing_packages:
                    if self.install_package(package):
                        success_count += 1
                
                print(f"\n✅ {success_count}/{len(missing_packages)} pacotes instalados com sucesso!")
                
                if success_count < len(missing_packages):
                    print("\n⚠️ Alguns pacotes não puderam ser instalados.")
                    print("Tente instalar manualmente:")
                    print(f"   {self.pip_path} install {' '.join(missing_packages)}")
                    return False
                return True
            else:
                print("\n❌ Instalação cancelada pelo usuário.")
                return False
        else:
            print("\n✅ Todas as dependências estão instaladas!")
            return True

class ServerManager:
    """Gerencia o servidor Flask"""
    
    def __init__(self, port=5000):
        self.port = port
        self.server_process = None
        self.is_running = False
        
    def is_port_available(self, port):
        """Verifica se a porta está disponível"""
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                s.bind(('localhost', port))
                return True
        except:
            return False
    
    def find_available_port(self, start_port=5000, max_attempts=10):
        """Encontra uma porta disponível"""
        for port in range(start_port, start_port + max_attempts):
            if self.is_port_available(port):
                return port
        return None
    
    def start_server(self):
        """Inicia o servidor Flask em um processo separado"""
        print("\n" + "="*60)
        print("🚀 INICIANDO SERVIDOR")
        print("="*60)
        
        # Encontra porta disponível
        available_port = self.find_available_port(self.port)
        if not available_port:
            print(f"❌ Não foi possível encontrar uma porta disponível entre {self.port}-{self.port+10}")
            return False
        
        self.port = available_port
        
        # Cria arquivo de configuração da porta
        config_data = {'port': self.port, 'url': f'http://localhost:{self.port}'}
        with open('server_config.json', 'w') as f:
            json.dump(config_data, f)
        
        print(f"📡 Porta {self.port} selecionada")
        
        # Inicia o servidor em um novo processo
        try:
            # Verifica o sistema operacional
            if sys.platform == 'win32':
                creationflags = subprocess.CREATE_NEW_CONSOLE
            else:
                creationflags = 0
            
            # Comando para iniciar o servidor
            server_script = os.path.join(os.path.dirname(__file__), 'app.py')
            
            self.server_process = subprocess.Popen(
                [sys.executable, server_script],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                creationflags=creationflags if sys.platform == 'win32' else 0
            )
            
            # Aguarda o servidor iniciar
            print("⏳ Aguardando servidor iniciar...")
            time.sleep(3)
            
            # Verifica se o servidor está rodando
            if self.check_server_health():
                self.is_running = True
                print(f"✅ Servidor iniciado com sucesso!")
                print(f"🌐 URL: http://localhost:{self.port}")
                return True
            else:
                print("❌ Servidor não respondeu")
                return False
                
        except Exception as e:
            print(f"❌ Erro ao iniciar servidor: {str(e)}")
            return False
    
    def check_server_health(self):
        """Verifica se o servidor está respondendo"""
        try:
            import urllib.request
            url = f"http://localhost:{self.port}/dados"
            response = urllib.request.urlopen(url, timeout=5)
            return response.getcode() == 200
        except:
            return False
    
    def stop_server(self):
        """Para o servidor"""
        if self.server_process:
            print("\n🛑 Parando servidor...")
            self.server_process.terminate()
            self.server_process.wait(timeout=5)
            self.is_running = False
            print("✅ Servidor parado")

def create_desktop_shortcut():
    """Cria um atalho na área de trabalho (Windows)"""
    if sys.platform != 'win32':
        return
    
    try:
        import winshell
        from win32com.client import Dispatch
        
        desktop = winshell.desktop()
        path = os.path.join(desktop, f"{APP_NAME}.lnk")
        target = sys.executable
        wDir = os.path.dirname(sys.executable)
        icon = target
        
        shell = Dispatch('WScript.Shell')
        shortcut = shell.CreateShortCut(path)
        shortcut.Targetpath = target
        shortcut.WorkingDirectory = wDir
        shortcut.IconLocation = icon
        shortcut.save()
        
        print(f"✅ Atalho criado na área de trabalho: {path}")
    except:
        print("ℹ️ Atalho na área de trabalho não criado (opcional)")

def print_banner():
    """Imprime o banner do aplicativo"""
    banner = f"""
╔══════════════════════════════════════════════════════════════╗
║                                                              ║
║   🧳 GERENCIADOR DE QR CODES PARA MALAS v{APP_VERSION}           ║
║                                                              ║
║   Sistema Inteligente de Rastreamento de Bagagens            ║
║                                                              ║
╚══════════════════════════════════════════════════════════════╝
    """
    print(banner)

def main():
    """Função principal"""
    os.system('cls' if os.name == 'nt' else 'clear')
    print_banner()
    
    # Verifica e instala dependências
    dep_manager = DependencyManager()
    if not dep_manager.ensure_dependencies():
        print("\n❌ Não foi possível garantir todas as dependências.")
        input("\nPressione ENTER para sair...")
        sys.exit(1)
    
    # Cria pastas necessárias
    for folder in ['qrcodes_generated', 'temp']:
        Path(folder).mkdir(exist_ok=True)
    
    # Inicia o servidor
    server_manager = ServerManager(port=5000)
    if not server_manager.start_server():
        print("\n❌ Falha ao iniciar o servidor.")
        input("\nPressione ENTER para sair...")
        sys.exit(1)
    
    # Abre o navegador
    print(f"\n🌐 Abrindo navegador em http://localhost:{server_manager.port}")
    webbrowser.open(f'http://localhost:{server_manager.port}')
    
    # Cria atalho (opcional)
    if len(sys.argv) > 1 and sys.argv[1] == '--create-shortcut':
        create_desktop_shortcut()
    
    # Menu interativo
    print("\n" + "="*60)
    print("📋 MENU DE CONTROLE")
    print("="*60)
    print(f"🌐 Aplicação rodando em: http://localhost:{server_manager.port}")
    print("\nComandos disponíveis:")
    print("  [A] - Abrir no navegador novamente")
    print("  [S] - Ver status do servidor")
    print("  [Q] - Encerrar aplicação")
    print("="*60)
    
    try:
        while True:
            command = input("\n> ").strip().lower()
            
            if command in ['q', 'quit', 'exit']:
                print("\n👋 Encerrando aplicação...")
                server_manager.stop_server()
                break
            elif command in ['a', 'abrir']:
                webbrowser.open(f'http://localhost:{server_manager.port}')
                print(f"✅ Navegador aberto!")
            elif command in ['s', 'status']:
                if server_manager.check_server_health():
                    print(f"✅ Servidor ONLINE em http://localhost:{server_manager.port}")
                else:
                    print("❌ Servidor OFFLINE")
            else:
                print("Comando não reconhecido. Use: A (Abrir), S (Status), Q (Sair)")
                
    except KeyboardInterrupt:
        print("\n\n👋 Encerrando aplicação...")
        server_manager.stop_server()
    
    print("\n✅ Aplicação encerrada. Até logo!")
    time.sleep(1)

if __name__ == "__main__":
    main()