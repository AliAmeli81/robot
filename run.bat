@echo off
REM اسکریپت اجرای ربات سماد برای استفاده در Task Scheduler ویندوز
REM مسیرها را مطابق سیستم خود تغییر دهید.

REM --- مسیر ریشه‌ی پروژه ---
cd /d "C:\Users\Hossein\ZCodeProject\samad_food_bot"

REM --- مسیر پایتون (اگر از venv استفاده می‌کنید، مسیر آن را بگذارید) ---
set PYTHON="C:\Users\Hossein\ZCodeProject\samad_food_bot\venv\Scripts\python.exe"
REM اگر venv ندارید، خط بالا را کامنت و خط پایین را فعال کنید:
REM set PYTHON=python

REM --- اجرای ربات ---
%PYTHON% main.py

REM خروجی برای لاگ زمان‌بندی‌گر
exit /b %ERRORLEVEL%
