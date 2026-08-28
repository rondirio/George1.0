@echo off
title George - NetoNerd
color 0B

echo.
echo  ╔══════════════════════════════════╗
echo  ║   George - NetoNerd  v2.0        ║
echo  ║   Iniciando...                   ║
echo  ╚══════════════════════════════════╝
echo.

set GEORGE_DIR=C:\xampp\htdocs\George\George\George

:: Verifica Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERRO] Python nao encontrado. Instale em python.org
    pause
    exit /b 1
)

:: Verifica/inicia Ollama
echo [1/3] Verificando Ollama...
curl -s http://localhost:11434/api/tags >nul 2>&1
if errorlevel 1 (
    echo       Iniciando Ollama...
    start /min "" ollama serve
    timeout /t 3 /nobreak >nul
) else (
    echo       Ollama ok.
)

:: Instala dependencias se necessario
echo [2/3] Verificando dependencias...
pip show flask >nul 2>&1
if errorlevel 1 (
    echo       Instalando...
    pip install flask flask-cors requests -q
)

:: Inicia backend
echo [3/3] Subindo George...
start /min "George_Backend" python "%GEORGE_DIR%\backend\george.py"
timeout /t 2 /nobreak >nul

:: Abre interface
start "" "%GEORGE_DIR%\frontend\index.html"

echo.
echo  George no ar! Pode fechar essa janela.
echo  Para encerrar o backend, feche a janela "George_Backend".
echo.
pause >nul
