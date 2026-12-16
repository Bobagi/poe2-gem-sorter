@echo off
REM Para quem tem Python instalado: instala as dependencias e roda.
python -m pip install -q -r "%~dp0requirements.txt"
python "%~dp0gem_sorter.py"
pause
