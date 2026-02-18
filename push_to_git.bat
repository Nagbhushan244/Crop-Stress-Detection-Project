@echo off
echo ==========================================
echo  Pushing Crop Stress Detection to GitHub
echo ==========================================

git init
git add .
git commit -m "Initial commit: Complete Crop Stress Detection System"
git branch -M main
git remote add origin https://github.com/Nagbhushan244/Crop-Stress-Detection-Project.git
git push -u origin main

echo.
echo Done!
pause