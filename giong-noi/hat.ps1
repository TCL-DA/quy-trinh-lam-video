# Hát lại một bài bằng giọng của bạn.   .\hat.ps1 -BaiNhac <file> -Ten <ten> [-Tu giây] [-Dai giây] [-Nang 0|12|-12] [-Mau file.wav]
param([Parameter(Mandatory)][string]$BaiNhac, [Parameter(Mandatory)][string]$Ten, [double]$Tu = 0, [double]$Dai = 0,
    [ValidateSet(-12, 0, 12)][int]$Nang = 0, [string]$Mau)
. "$PSScriptRoot\_chung.ps1"
$Py = "$PSScriptRoot\venv-hat\Scripts\python.exe"
if (-not (Test-Path $Py)) { throw 'Chưa cài phần hát. Chạy cai-giong.ps1 -CaHat trước.' }
if (-not (Test-Path -LiteralPath $BaiNhac)) { throw "Không có file nhạc: $BaiNhac" }
if (-not $Mau) { $Mau = (Get-ChildItem "$env:GIONG_KHO\mau\mau_*.wav" -ErrorAction SilentlyContinue | Sort-Object Name | Select-Object -Last 1).FullName }
if (-not $Mau) { throw 'Chưa có mẫu giọng. Chạy mo-giong.ps1 và thu mẫu trước.' }
$d = "$env:GIONG_KHO\hat\$Ten"
New-Item -ItemType Directory -Force $d, "$env:GIONG_KHO\ra" | Out-Null
$ts = @("$PSScriptRoot\hat.py", $BaiNhac, $Mau, $d, '--tu', $Tu, "--nang=$Nang")
if ($Dai -gt 0) { $ts += @('--dai', $Dai) }
& $Py @ts
if ($LASTEXITCODE -ne 0) { throw 'Làm bài hát bị lỗi, xem lỗi ở trên.' }
$ra = "$env:GIONG_KHO\ra\$Ten.mp3"
Copy-Item -LiteralPath "$d\$([IO.Path]::GetFileNameWithoutExtension($BaiNhac))__giong-moi.mp3" $ra -Force
Write-Host "XONG: $ra"
