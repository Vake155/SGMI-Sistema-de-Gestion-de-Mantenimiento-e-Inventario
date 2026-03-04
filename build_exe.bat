@echo off
REM Moverse siempre a la carpeta donde esta este .bat
cd /d "%~dp0"

echo ============================================
echo  SGMI V1.0 - Generar ejecutable (.exe)
echo ============================================
echo Directorio de trabajo: %CD%
echo.

REM Verificar que el .spec existe
if not exist "SGMI_V1.0.spec" (
    echo ERROR: No se encontro SGMI_V1.0.spec en %CD%
    echo Asegurate de que SGMI_V1.0.spec esta en la misma carpeta que este .bat
    pause
    exit /b 1
)

REM Verificar que el .venv existe
if not exist ".venv\Scripts\activate.bat" (
    echo ERROR: No se encontro el entorno virtual .venv
    echo Ejecuta primero setup.bat para crearlo.
    pause
    exit /b 1
)

REM Activar el entorno virtual
echo [1/3] Activando .venv...
call .venv\Scripts\activate.bat

REM Limpiar builds anteriores
echo [2/3] Limpiando builds anteriores...
if exist build rmdir /s /q build
if exist dist rmdir /s /q dist

REM Generar el .exe con el archivo .spec
echo [3/3] Compilando con PyInstaller...
pyinstaller SGMI_V1.0.spec
if %errorlevel% neq 0 (
    echo.
    echo ERROR durante la compilacion. Revisa los mensajes anteriores.
    pause
    exit /b 1
)

echo.
echo ============================================
echo  Proceso completado!
echo  El ejecutable esta en: dist\SGMI_V1.0.exe
echo ============================================
echo.
pause
