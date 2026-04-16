GERENCIADOR DE QR CODES PARA MALAS v2.0
========================================

SISTEMA DE REQUISITOS MÍNIMOS:
- Windows 7/8/10/11, Linux ou macOS
- 4GB RAM recomendado
- 100MB de espaço em disco

COMO USAR:
1. Execute o arquivo GerenciadorQRCode_Malas.exe
2. O sistema verificará e instalará automaticamente as dependências necessárias
3. O servidor iniciará automaticamente
4. O navegador abrirá com a interface do sistema
5. Use o menu no terminal para controlar a aplicação

FUNCIONALIDADES:
✓ Registro de malas danificadas com QR Code
✓ Upload de planilhas Excel com múltiplos registros
✓ Hash único de identificação para cada mala
✓ Rastreamento por cor, tipo e nível de dano
✓ Interface web responsiva e moderna
✓ Banco de dados SQLite integrado
✓ Auto-instalação de dependências

PRIMEIRO ACESSO:
- A aplicação estará disponível em: http://localhost:5000
- Caso a porta 5000 esteja ocupada, uma porta alternativa será usada

PASTAS IMPORTANTES:
/qrcodes_generated/ - QR Codes gerados
/temp/ - Arquivos temporários
dados.db - Banco de dados SQLite

SUPORTE:
Em caso de problemas, verifique:
1. Se o Python está instalado corretamente
2. Se há espaço em disco disponível
3. Se o firewall não está bloqueando a porta

DESENVOLVIDO COM:
- Python 3.x
- Flask
- SQLite
- HTML5/CSS3/JavaScript