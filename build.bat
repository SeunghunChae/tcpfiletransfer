@echo off
REM ===== PyInstaller 실행 스크립트 =====
REM 이 배치파일은 server.py, client.py 를 각각 exe로 빌드합니다.

echo [1/2] 서버 실행파일 빌드 중...
pyinstaller --onefile --noconsole server.py

echo [2/2] 클라이언트 실행파일 빌드 중...
pyinstaller --onefile --noconsole client.py

echo 빌드 완료!
echo dist 폴더 안에서 server.exe 와 client.exe 를 확인하세요.

pause