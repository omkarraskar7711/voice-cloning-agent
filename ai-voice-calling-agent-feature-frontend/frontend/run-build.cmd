@echo off
cd /d "c:\Users\ASUS\ai-voice-calling-agent\frontend"
call npm install > install-out.txt 2>&1
echo INSTALL_EXIT:%ERRORLEVEL% >> install-out.txt
call npm run build > build-out.txt 2>&1
echo BUILD_EXIT:%ERRORLEVEL% >> build-out.txt
