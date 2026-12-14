@echo off
rem Windows: run the sync and append the result to sync.log next to this file.
rem In Task Scheduler start it through conhost so Windows Terminal does not kill it (see docs/03-run-it-daily.md):
rem   Program:   C:\Windows\System32\conhost.exe
rem   Arguments: --headless C:\path\to\google-reviews-sync\examples\run_sync.cmd
rem Put your .env in the same folder as this file.
cd /d "%~dp0"
echo ==== %date% %time% >> "%~dp0sync.log"
gbp-reviews-sync run >> "%~dp0sync.log" 2>&1
