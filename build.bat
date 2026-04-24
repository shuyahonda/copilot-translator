@echo off
REM Build a standalone Windows executable with PyInstaller
pip install pyinstaller
pyinstaller --noconsole --onefile --name CopilotTranslator --icon icon.ico main.py
echo.
echo Build complete. Executable is in dist\CopilotTranslator.exe
