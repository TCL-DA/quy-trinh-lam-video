# Đọc chữ bằng giọng của bạn.   .\doc.ps1 -Chu "..." -Ten ten-file [-NgonNgu vi|en] [-TocDo 1.0]
param([Parameter(Mandatory)][string]$Chu, [Parameter(Mandatory)][string]$Ten, [ValidateSet('vi', 'en')][string]$NgonNgu = 'vi', [double]$TocDo = 1.0)
. "$PSScriptRoot\_chung.ps1"
$Py = "$PSScriptRoot\venv\Scripts\python.exe"
if (-not (Test-Path $Py)) { throw 'Chưa cài. Chạy cai-giong.ps1 trước.' }
$ra = "$env:GIONG_KHO\ra\$Ten.mp3"
if (Test-Path $ra) { throw "Đã có $ra, đặt tên khác." }
& $Py "$PSScriptRoot\doc_chu.py" $Chu $ra $NgonNgu $TocDo.ToString([cultureinfo]::InvariantCulture)
if ($LASTEXITCODE -ne 0) { throw 'Đọc không thành, xem lỗi ở trên.' }
