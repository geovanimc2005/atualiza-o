@echo off
title Instalador - Gerenciador QR Code Malas
color 0A

echo ============================================================
echo    INSTALADOR - GERENCIADOR QR CODE MALAS
echo ============================================================
echo.

echo [1/4] Verificando Python...
python --version >nul 2>&1
if errorlevel 1 (
    echo ERRO: Python nao encontrado!
    echo Por favor, instale o Python 3.7 ou superior
    echo Download: https://www.python.org/downloads/
    pause
    exit /b 1
)
echo OK - Python encontrado!

echo.
echo [2/4] Instalando dependencias...
python -m pip install --upgrade pip
python -m pip install flask flask-cors pandas qrcode Pillow openpyxl pyinstaller

echo.
echo [3/4] Gerando executavel...
python build_exe.py

echo.
echo [4/4] Finalizando...
echo.
echo ============================================================
echo    INSTALACAO CONCLUIDA!
echo ============================================================
echo.
echo O executavel esta na pasta: dist\
echo.
echo Deseja executar agora? (S/N)
set /p run_now=

if /i "%run_now%"=="S" (
    start dist\GerenciadorQRCode_Malas.exe
)

pause