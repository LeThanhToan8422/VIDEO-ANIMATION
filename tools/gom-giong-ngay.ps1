# Mỗi ngày (sau 15:00, khi hạn mức Gemini làm mới): tạo giọng Gemini 3.8 cho các câu của kịch bản làm DỮ LIỆU LoRA, rồi thu gom vào kho.
# Dùng tay:  powershell -File tools/gom-giong-ngay.ps1      (hoặc đăng ký Task Scheduler lúc 15:05 hằng ngày)
$ErrorActionPreference = 'Continue'; Set-Location (Split-Path $PSScriptRoot -Parent)
$env:CHUNK_CHARS = '1'; $env:PYTHONIOENCODING = 'utf-8'; $py = '.venv-tts\Scripts\python.exe'
foreach ($ep in 'du-lieu-tap1', 'du-lieu-giongke3') {
  Write-Host "== $ep =="; & $py tools\tao-giong.py $ep --chi-gemini   # dừng êm khi hết lượt, câu đã xong được giữ lại
}
& $py tools\kho-lora.py
