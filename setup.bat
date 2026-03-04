@echo off
echo ============================================
echo  SGMI V1.0 - Crear entorno virtual (.venv)
echo ============================================

REM Buscar Python en rutas comunes
set PYTHON_EXE=

REM Intentar py launcher primero (mas comun en Windows)
where py >nul 2>&1
if %errorlevel%==0 (
    set PYTHON_EXE=py
    goto :found
)

REM Intentar python3
where python3 >nul 2>&1
if %errorlevel%==0 (
    set PYTHON_EXE=python3
    goto :found
)

REM Intentar python
where python >nul 2>&1
if %errorlevel%==0 (
    set PYTHON_EXE=python
    goto :found
)

REM Buscar manualmente en rutas tipicas de instalacion
for %%V in (313 312 311 310 39 38) do (
    if exist "C:\Python%%V\python.exe" (
        set PYTHON_EXE=C:\Python%%V\python.exe
        goto :found
    )
    if exist "%LOCALAPPDATA%\Programs\Python\Python%%V\python.exe" (
        set PYTHON_EXE=%LOCALAPPDATA%\Programs\Python\Python%%V\python.exe
        goto :found
    )
)

REM No se encontro Python
echo.
echo ERROR: No se encontro Python instalado.
echo.
echo Soluciones:
echo  1. Instala Python desde https://www.python.org/downloads/
echo     IMPORTANTE: Marca la casilla "Add Python to PATH" durante la instalacion.
echo  2. O abre Configuracion ^> Aplicaciones ^> Alias de ejecucion
echo     y desactiva los alias de python.exe y python3.exe
echo.
pause
exit /b 1

:found
echo Python encontrado: %PYTHON_EXE%
%PYTHON_EXE% --version
echo.

REM Crear el entorno virtual
echo [1/3] Creando entorno virtual .venv...
%PYTHON_EXE% -m venv .venv
if %errorlevel% neq 0 (
    echo ERROR al crear el entorno virtual.
    pause
    exit /b 1
)

REM Activar el entorno virtual
echo [2/3] Activando .venv e instalando dependencias...
call .venv\Scripts\activate.bat

REM Actualizar pip
python -m pip install --upgrade pip

REM Instalar dependencias
pip install -r requirements.txt
if %errorlevel% neq 0 (
    echo.
    echo ERROR al instalar dependencias. Revisa tu conexion a internet.
    pause
    exit /b 1
)

echo.
echo [3/3] Listo!
echo El entorno virtual esta en: .venv\
echo Para activarlo manualmente: .venv\Scripts\activate.bat
echo.
pause
