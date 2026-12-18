Write-Host "=== STEP 1: DOWNLOADING LATEST DATA ===" -ForegroundColor Cyan
& "C:\Users\ajgho\AppData\Local\Microsoft\WindowsApps\python3.11.exe" "C:\Users\ajgho\Stocks Program\Run Program\Download.py"

Write-Host "`n=== STEP 2: LAUNCHING DASHBOARD ===" -ForegroundColor Yellow
Write-Host "Dashboard launched in a separate window. Close that window when finished to automatically trigger the upload."

$pythonExe = "C:\Users\ajgho\AppData\Local\Microsoft\WindowsApps\python3.11.exe"
$appArgs = "-m streamlit run `"C:\Users\ajgho\Stocks Program\Program\Main_Dashboard.py`""

# Opens Streamlit in its own window and waits for it to close before continuing
Start-Process -FilePath $pythonExe -ArgumentList $appArgs -Wait

Write-Host "`n=== STEP 3: UPLOADING DATA ===" -ForegroundColor Green
& "C:\Users\ajgho\AppData\Local\Microsoft\WindowsApps\python3.11.exe" "C:\Users\ajgho\Stocks Program\Run Program\Upload.py"

Write-Host "`nProcess finished successfully!" -ForegroundColor Cyan
Read-Host -Prompt "Press Enter to exit..."