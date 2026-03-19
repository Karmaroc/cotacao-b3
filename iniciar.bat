@echo off
echo Iniciando Backend...
cd /d "C:\Users\Vitor\OneDrive\Desktop\Cotacao\backend"
start "Backend" python main.py

echo Aguardando 3 segundos para o backend iniciar...
timeout /t 3 /nobreak >nul

echo Iniciando Frontend...
cd /d "C:\Users\Vitor\OneDrive\Desktop\Cotacao\frontend"
start "Frontend" npm run dev

echo Serviços iniciados!
echo Backend: http://localhost:8000
echo Frontend: http://localhost:3000
pause
