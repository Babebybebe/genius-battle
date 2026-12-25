@echo off
chcp 65001 >nul
title Genius Battle Room
cd /d "%~dp0"
node room\server.js 8080
pause
