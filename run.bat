@echo off
cd /d "%~dp0"

py -m pipenv --version >nul 2>&1
if errorlevel 1 (
    echo Installing pipenv, one moment...
    py -m pip install --user pipenv
    py -m pipenv --version >nul 2>&1
    if errorlevel 1 (
        echo.
        echo Could not install pipenv. Please see the troubleshooting section of the README.md
        pause
        exit /b 1
    )
)

py -m pipenv install
if "%~1"=="" (
    py -m pipenv run python parse_invoices.py
) else (
    py -m pipenv run python parse_invoices.py "%~1"
)
pause
