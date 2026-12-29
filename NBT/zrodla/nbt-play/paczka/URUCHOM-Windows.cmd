@echo off
title NBT Play
cd /d "%~dp0"
if not exist python\python.exe (
  echo Najpierw rozpakuj caly plik ZIP, potem uruchom ten plik z rozpakowanego folderu.
  pause
  exit /b 1
)
python\python.exe -I program\instalator.py
if errorlevel 1 pause
