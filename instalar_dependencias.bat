@echo off
echo ==========================================
echo Instalador de Dependencias
echo Sistema de Gestion de Expedientes - Cloud
echo ==========================================
echo.

echo Instalando pandas...
python -m pip install pandas --quiet
if errorlevel 1 (
    echo ERROR instalando pandas
    pause
    exit /b 1
)
echo [OK] pandas instalado

echo Instalando openpyxl...
python -m pip install openpyxl --quiet
if errorlevel 1 (
    echo ERROR instalando openpyxl
    pause
    exit /b 1
)
echo [OK] openpyxl instalado

echo Instalando gspread...
python -m pip install gspread --quiet
if errorlevel 1 (
    echo ERROR instalando gspread
    pause
    exit /b 1
)
echo [OK] gspread instalado

echo Instalando google-auth...
python -m pip install google-auth --quiet
if errorlevel 1 (
    echo ERROR instalando google-auth
    pause
    exit /b 1
)
echo [OK] google-auth instalado

echo Instalando google-auth-oauthlib...
python -m pip install google-auth-oauthlib --quiet
if errorlevel 1 (
    echo ERROR instalando google-auth-oauthlib
    pause
    exit /b 1
)
echo [OK] google-auth-oauthlib instalado

echo Instalando google-auth-httplib2...
python -m pip install google-auth-httplib2 --quiet
if errorlevel 1 (
    echo ERROR instalando google-auth-httplib2
    pause
    exit /b 1
)
echo [OK] google-auth-httplib2 instalado

echo.
echo ==========================================
echo Todas las dependencias instaladas!
echo ==========================================
echo.
echo Ahora puedes ejecutar el programa con:
echo   python gestor_expedientes_diabetes_cloud.py
echo.
echo O usa: iniciar_programa.bat
echo.
pause
