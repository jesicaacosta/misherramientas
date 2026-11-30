@echo off
cd /d "%~dp0"
echo Instalando dependencias (solo tarda la primera vez)...
pip install -r requirements.txt -q
python app.py
