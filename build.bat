@echo off
echo ==========================================
echo BioSync Build Script
echo ==========================================
echo.

echo Step 1: Installing dependencies...
python -m pip install -r requirements.txt
echo.

echo Step 2: Building application...
python setup.py build
echo.

echo ==========================================
echo Build Complete!
echo ==========================================
echo.
echo Your application is ready in the build folder.
echo Navigate to: build\exe.win-amd64-3.x\
echo Run: BioSync.exe
echo.
pause
