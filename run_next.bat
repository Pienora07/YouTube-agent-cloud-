@echo off
REM Task Scheduler is file ko chalaye ga. Ye sirf agli video BANATA hai, upload nahi karta.
cd /d "%~dp0"
python main.py next >> run_log.txt 2>&1
