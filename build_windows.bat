@echo off
echo.
echo  ===============================================
echo   Building DropBeam.exe (Windows)
echo  ===============================================
echo.

echo  Installing dependencies...
python -m pip install -r requirements.txt
if errorlevel 1 goto failed
python -m pip install pyinstaller
if errorlevel 1 goto failed

echo.
echo  Building single-file .exe ...
python -m PyInstaller --onefile --name DropBeam --console server.py
if errorlevel 1 goto failed

echo.
if exist dist\DropBeam.exe (
    echo  DONE. Your file is at: dist\DropBeam.exe
    echo  Copy it anywhere and double-click to run.
    echo  Uploaded files will be stored in an uploads folder beside the EXE.
) else (
    goto failed
)
echo.
pause
exit /b 0

:failed
echo  Build failed - check the errors above.
echo.
pause
exit /b 1
