@echo off
REM Playwright Browser CLI Launcher
cd /d "%~dp0playwright-browser-skill"
python playwright-browser.py %*
