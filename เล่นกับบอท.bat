@echo off
chcp 65001 >nul
title Genius Battle Solo
cd /d "%~dp0"
node room\solo.js 8090
pause
