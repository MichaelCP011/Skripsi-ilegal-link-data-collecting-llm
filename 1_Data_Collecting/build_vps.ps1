# Script cross-compile Collector Go menjadi 1 binary Linux (amd64) untuk VPS Singapura
$ErrorActionPreference = 'Stop'
$goBin = if (Get-Command go -ErrorAction SilentlyContinue) { 'go' } else { 'C:\Program Files\Go\bin\go.exe' }

Write-Host "Membangun binary Linux (amd64) untuk VPS Singapura..." -ForegroundColor Cyan
$env:GOOS = "linux"
$env:GOARCH = "amd64"
$env:CGO_ENABLED = "0"

& $goBin build -ldflags="-s -w" -o collector_linux .

Remove-Item Env:GOOS, Env:GOARCH, Env:CGO_ENABLED -ErrorAction SilentlyContinue
$info = Get-Item collector_linux
Write-Host ("Berhasil! File: {0} ({1:N2} MB)" -f $info.FullName, ($info.Length / 1MB)) -ForegroundColor Green
