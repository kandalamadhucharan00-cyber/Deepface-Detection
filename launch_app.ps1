#!/usr/bin/env pwsh
# Launch DeepFake Detection System
# This script starts the Streamlit web application

Write-Host "====================================" -ForegroundColor Cyan
Write-Host "DeepFake Detection System" -ForegroundColor Cyan
Write-Host "====================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Starting Streamlit application..." -ForegroundColor Green
Write-Host ""
Write-Host "The app will open in your default browser at:" -ForegroundColor Yellow
Write-Host "http://localhost:8501" -ForegroundColor Yellow
Write-Host ""
Write-Host "Press Ctrl+C to stop the application" -ForegroundColor Yellow
Write-Host ""

# Change to script directory
Set-Location $PSScriptRoot

# Launch Streamlit
streamlit run app.py
