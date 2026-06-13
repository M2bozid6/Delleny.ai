@echo off
cd /d %~dp0\mobile_app
echo Replace YOUR_LAPTOP_IP with your laptop IPv4 address before running.
flutter run --dart-define=API_BASE_URL=http://YOUR_LAPTOP_IP:8000
