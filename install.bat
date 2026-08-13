@echo off
title Secres Sniper - Installer
echo =====================================
echo  SECRES SNIPER - INSTALLER
echo =====================================
echo.

python -m pip install --upgrade pip
python -m pip install -r requirements.txt

echo.
echo ✅ Requirements installed from requirements.txt
echo.
python install.py
pause