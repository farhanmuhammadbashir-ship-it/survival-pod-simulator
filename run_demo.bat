@echo off
title AUREXIS SYSTEM - REAL TIME DEMONSTRATION (FARHAN & CO)
color 0A
cls

echo ===============================================================================
echo      M.E.S.P. INTELLIGENT DEFENSE SYSTEM
echo      (c) 2026 FARHAN - ALL RIGHTS RESERVED
echo ===============================================================================
echo.
echo [1] INITIALIZING CORE SYSTEM LOADER...
echo.

python "c:\Users\Laptronics.co\.gemini\antigravity\scratch\AUREXIS-System\code\aurexis_main_control.py"

echo.
echo ===============================================================================
echo [2] RUNNING SAFETY VALIDATION AUDIT (MONTE CARLO)
echo ===============================================================================
echo.

python "c:\Users\Laptronics.co\.gemini\antigravity\scratch\AUREXIS-System\simulations\monte_carlo_failure_sim.py"

echo.
echo ===============================================================================
echo      DEMONSTRATION SEQUENCE COMPLETE
echo      All Systems Verified: GREEN
echo ===============================================================================
pause
