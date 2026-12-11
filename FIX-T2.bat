@echo off
REM MacBreeze 2.2 bietet die signierte T2-Einrichtung separat in der App an.
REM Keine Aenderungen an Testsignatur, Startsicherheit oder vorhandenen Treibern.
if not exist "%~dp0build\MacBreeze.exe" (
  echo Bitte zuerst build.bat ausfuehren.
  exit /b 1
)
start "MacBreeze" "%~dp0build\MacBreeze.exe"
