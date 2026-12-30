$ErrorActionPreference = "Stop"

$checks = @(
    @{ Name = "FastAPI backend"; Url = "http://127.0.0.1:8000/api/health" },
    @{ Name = "React frontend"; Url = "http://127.0.0.1:5173/" }
)

$failed = $false
foreach ($check in $checks) {
    try {
        $response = Invoke-WebRequest -UseBasicParsing -Uri $check.Url -TimeoutSec 5
        if ($response.StatusCode -ne 200) {
            throw "Unexpected HTTP status $($response.StatusCode)"
        }
        Write-Host "[PASS] $($check.Name) (HTTP $($response.StatusCode))" -ForegroundColor Green
    }
    catch {
        $failed = $true
        Write-Host "[FAIL] $($check.Name): $($_.Exception.Message)" -ForegroundColor Red
    }
}

if ($failed) {
    Write-Host "Start the backend and React app with start_all.bat."
    exit 1
}

Write-Host "Application is ready: http://127.0.0.1:5173"
