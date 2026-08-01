@echo off
title AUREXIS Demo Launcher
cd /d "%~dp0"

echo ==================================================================
echo    AUREXIS  -  launching the console + a public shareable link
echo ==================================================================
echo.
echo  [1/2] Starting the AUREXIS server...
start "AUREXIS Server" /min cmd /c "cd /d "%~dp0code" && python server.py"

echo        waiting for it to boot...
timeout /t 6 /nobreak >nul

echo  [2/2] Opening the public tunnel (Cloudflare)...
echo.
echo  ------------------------------------------------------------------
echo   YOUR SHAREABLE LINK will appear below inside a box, looking like:
echo        https://something-random.trycloudflare.com
echo   Send that link to anyone. Keep THIS window open to stay live.
echo   Close this window (or press Ctrl+C) to take the link down.
echo  ------------------------------------------------------------------
echo.

"%~dp0cloudflared.exe" tunnel --url http://localhost:8000 --no-autoupdate

echo.
echo  Tunnel closed. The server may still be running in the minimized
echo  "AUREXIS Server" window - close that too when you're done.
pause
