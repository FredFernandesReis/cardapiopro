@echo off
chcp 65001 >nul
cd /d "%~dp0"

echo ========================================
echo   CardapioPro - Publicar com ngrok
echo ========================================
echo.

REM Libera porta 8000
for /f "tokens=5" %%a in ('netstat -ano ^| findstr ":8000" ^| findstr LISTENING') do (
    echo Encerrando processo na porta 8000 (PID %%a)...
    taskkill /F /PID %%a >nul 2>&1
    timeout /t 2 /nobreak >nul
)

if not exist "db.sqlite3" (
    echo Criando banco de dados...
    python manage.py migrate
    python manage.py setup_demo
)

echo.
echo [1/2] Iniciando servidor Django...
start "CardapioPro - Django" cmd /k "cd /d "%~dp0" && python manage.py runserver 0.0.0.0:8000"

timeout /t 4 /nobreak >nul

echo [2/2] Iniciando ngrok...
start "CardapioPro - ngrok" cmd /k "ngrok http 8000"

echo.
echo ========================================
echo   PRONTO! Siga estes passos:
echo ========================================
echo.
echo 1. Na janela do NGROK, copie o link HTTPS
echo    Exemplo: https://abc123.ngrok-free.app
echo.
echo 2. Compartilhe estes links:
echo    - Criar loja:  SEU-LINK/criar-loja/
echo    - Login:       SEU-LINK/login/
echo    - Cardapio demo: SEU-LINK/demo/
echo.
echo 3. Mantenha as DUAS janelas abertas!
echo    (Django + ngrok)
echo.
echo 4. No celular, ao abrir o link ngrok,
echo    clique em "Visit Site" se aparecer aviso.
echo.
echo ========================================
pause
