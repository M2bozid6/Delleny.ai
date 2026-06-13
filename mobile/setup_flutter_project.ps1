param(
    [string]$ProjectPath = "mobile_app"
)

$ErrorActionPreference = "Stop"

if (-not (Get-Command flutter -ErrorAction SilentlyContinue)) {
    Write-Host "Flutter is not installed or not added to PATH." -ForegroundColor Red
    exit 1
}

$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$sourceDir = Join-Path $scriptDir "source"
$androidOverridesDir = Join-Path $scriptDir "android_overrides"

if (-not (Test-Path $ProjectPath)) {
    flutter create $ProjectPath
}

Copy-Item (Join-Path $sourceDir "pubspec.yaml") (Join-Path $ProjectPath "pubspec.yaml") -Force
Copy-Item (Join-Path $sourceDir "lib") (Join-Path $ProjectPath "lib") -Recurse -Force
Copy-Item (Join-Path $androidOverridesDir "app") (Join-Path $ProjectPath "android") -Recurse -Force

Push-Location $ProjectPath
flutter pub get
Pop-Location

Write-Host "Flutter project is ready at: $ProjectPath" -ForegroundColor Green
Write-Host "Run on emulator:" -ForegroundColor Cyan
Write-Host "flutter run --dart-define=API_BASE_URL=http://10.0.2.2:8000"
Write-Host "Run on Android phone:" -ForegroundColor Cyan
Write-Host "flutter run --dart-define=API_BASE_URL=http://YOUR_LAPTOP_IP:8000"
