@echo off
cd /d %~dp0\mobile_app
flutter run --dart-define=API_BASE_URL=http://10.0.2.2:8000
