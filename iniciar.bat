@echo off
chcp 65001 >nul
cd /d "%~dp0"

echo ========================================
echo   CardapioPro
echo ========================================
echo.

REM Libera porta 8000 se estiver ocupada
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
echo Iniciando: python manage.py runserver
echo.
echo   http://127.0.0.1:8000/login/
echo   http://127.0.0.1:8000/demo/
echo.
echo   admin / admin123
echo   demo  / demo123
echo.
echo Pressione Ctrl+C para parar.
echo ========================================
echo.

python manage.py runserver
