# Mở trang thu giọng và đọc chữ tại http://127.0.0.1:8093
param([switch]$KhongMoTrang)
. "$PSScriptRoot\_chung.ps1"
$Py = "$PSScriptRoot\venv\Scripts\python.exe"
$Trang = 'http://127.0.0.1:8093'
if (-not (Test-Path $Py)) { throw 'Chưa cài. Chạy cai-giong.ps1 trước.' }
function Test-Trang { try { Invoke-WebRequest $Trang -TimeoutSec 2 -UseBasicParsing | Out-Null; $true } catch { $false } }
if (Test-Trang) { if (-not $KhongMoTrang) { Start-Process $Trang }; return }
$p = Start-Process $Py -ArgumentList "`"$PSScriptRoot\giong_app.py`"" -PassThru -NoNewWindow
foreach ($i in 1..150) {
    if ($p.HasExited) { throw "Trang không lên (mã $($p.ExitCode)). Kiểm tra bộ nhớ card đồ họa còn trống không." }
    if (Test-Trang) { break }
    Start-Sleep 2
}
if (-not $KhongMoTrang) { Start-Process $Trang }
Write-Host "Đang chạy $Trang. Xong thì bấm 'Xong, tắt chương trình' trên trang."
$p.WaitForExit()
