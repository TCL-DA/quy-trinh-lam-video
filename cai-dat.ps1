# Cài bộ công cụ làm video. Chạy được trên PowerShell 5.1 và 7.
#   powershell -ExecutionPolicy Bypass -File .\cai-dat.ps1 [-TuCaiPhanMem] [-Kho "D:\Video"] [-BoStickman]
param(
    [string]$Kho,
    [string]$ThuMucSkill = (Join-Path $HOME '.claude\skills'),
    [switch]$TuCaiPhanMem,
    [switch]$BoStickman,
    [switch]$KhongGhiBienMoiTruong
)
$ErrorActionPreference = 'Stop'
$Goc = $PSScriptRoot
if (-not $Kho) { $Kho = $env:VIDEO_KHO }
if (-not $Kho) { $Kho = Join-Path $HOME 'Videos\lam-video' }
$CongCu = Join-Path $Kho '_cong-cu'

function Write-Buoc([string]$Chu) { Write-Host "`n== $Chu" }
function Invoke-Lenh([string]$MoTa, [scriptblock]$Lenh) {
    & $Lenh | Out-Host
    if ($LASTEXITCODE -ne 0) { throw "$MoTa bị lỗi (mã $LASTEXITCODE)" }
}

# --- 1. Phần mềm nền
Write-Buoc 'Kiểm tra phần mềm nền'
$canCo = @(
    @{ Lenh = 'git';    Goi = 'Git.Git' },
    @{ Lenh = 'node';   Goi = 'OpenJS.NodeJS.LTS' },
    @{ Lenh = 'python'; Goi = 'Python.Python.3.11' },
    @{ Lenh = 'ffmpeg'; Goi = 'Gyan.FFmpeg' }
)
$thieu = @()
foreach ($c in $canCo) {
    $tim = Get-Command $c.Lenh -ErrorAction SilentlyContinue
    # Windows có sẵn python.exe giả, bấm vào chỉ mở Microsoft Store
    if ($tim -and $tim.Source -notlike '*\WindowsApps\python.exe') { Write-Host "  có    $($c.Lenh)" }
    else { Write-Host "  THIẾU $($c.Lenh)"; $thieu += $c }
}
if ($thieu.Count -gt 0) {
    if (-not $TuCaiPhanMem) {
        Write-Host "`nCài phần còn thiếu bằng các lệnh sau, mở lại PowerShell rồi chạy lại bộ cài:"
        foreach ($c in $thieu) { Write-Host "  winget install --id $($c.Goi) -e" }
        Write-Host 'Hoặc chạy lại bộ cài kèm -TuCaiPhanMem.'
        exit 1
    }
    foreach ($c in $thieu) {
        Invoke-Lenh "Cài $($c.Goi)" { winget install --id $c.Goi -e --accept-package-agreements --accept-source-agreements }
    }
    $env:Path = [Environment]::GetEnvironmentVariable('Path', 'Machine') + ';' + [Environment]::GetEnvironmentVariable('Path', 'User')
}
$banNode = [version]((node --version).TrimStart('v'))
if ($banNode -lt [version]'22.12.0') { throw "Node.js đang là $banNode, cần từ 22.12. Chạy: winget upgrade --id OpenJS.NodeJS.LTS -e" }

# --- 2. Công cụ mã nguồn mở, ghim đúng phiên bản
New-Item -ItemType Directory -Force $CongCu | Out-Null
$danhSach = @(
    @{ Ten = 'explainer-video'; Url = 'https://github.com/doorlessai/explainer-video.git'; Ma = '87e202fa6ffae90bac864def87792cfb425f0c62' },
    @{ Ten = 'seek2mp4'; Url = 'https://github.com/TongDucThanhNam/seek2mp4.git'; Ma = '15b069ec21604b6d3e8f2c4e8d1d35154e7f8bf8' }
)
if (-not $BoStickman) {
    $danhSach += @{ Ten = 'stickman-video-director'; Url = 'https://github.com/doorlessai/stickman-video-director.git'; Ma = 'd0a258a6d01139b2671c23f39d218ad15f287da2' }
}
foreach ($r in $danhSach) {
    $noi = Join-Path $CongCu $r.Ten
    $dauXong = Join-Path $noi '.git\cai-xong'
    if ((Test-Path $dauXong) -and ((Get-Content $dauXong -Raw).Trim() -eq $r.Ma)) { Write-Buoc "$($r.Ten): đã tải"; continue }
    Write-Buoc "Tải $($r.Ten)"
    if (-not (Test-Path (Join-Path $noi '.git'))) {
        New-Item -ItemType Directory -Force $noi | Out-Null
        Invoke-Lenh 'git init' { git -C $noi init -q }
        Invoke-Lenh 'git config' { git -C $noi config core.longpaths true }
        Invoke-Lenh 'git remote' { git -C $noi remote add origin $r.Url }
    }
    Invoke-Lenh "Tải $($r.Ten)" { git -C $noi fetch --depth 1 --progress origin $r.Ma }
    Invoke-Lenh "Mở $($r.Ten)" { git -C $noi -c advice.detachedHead=false checkout -q FETCH_HEAD }
    Set-Content -Path $dauXong -Value $r.Ma -Encoding ASCII
}

# --- 3. Bản vá giọng Việt cho explainer-video
$tepGiong = Join-Path $CongCu 'explainer-video\core\audio\tts_align.py'
if (-not (Select-String -Path $tepGiong -Pattern 'vi-VN-NamMinhNeural' -Quiet)) {
    Write-Buoc 'Thêm giọng tiếng Việt cho explainer-video'
    Invoke-Lenh 'Vá explainer-video' { git -C (Join-Path $CongCu 'explainer-video') apply --ignore-whitespace (Join-Path $Goc 'ban-va\explainer-video_giong-viet.patch') }
}

# --- 4. Thư viện
$noiNpm = @(
    @{ Noi = (Join-Path $CongCu 'explainer-video'); ThamSo = @('ci', '--ignore-scripts') },
    @{ Noi = (Join-Path $CongCu 'seek2mp4'); ThamSo = @('ci') }
)
if (-not $BoStickman) {
    $noiNpm += @{ Noi = (Join-Path $CongCu 'stickman-video-director\skills\directing-stickman-videos'); ThamSo = @('ci', '--ignore-scripts') }
}
foreach ($n in $noiNpm) {
    if (Test-Path (Join-Path $n.Noi 'node_modules\.package-lock.json')) { continue }
    Write-Buoc "Cài thư viện Node: $(Split-Path $n.Noi -Leaf)"
    $ts = $n.ThamSo
    Push-Location $n.Noi
    try { Invoke-Lenh 'npm ci' { npm.cmd @ts } } finally { Pop-Location }
}
Write-Buoc 'Cài thư viện Python'
Invoke-Lenh 'pip install' { python -m pip install --disable-pip-version-check -q -r (Join-Path $Goc 'requirements.txt') }

# --- 5. Nối skill
Write-Buoc "Nối skill vào $ThuMucSkill"
New-Item -ItemType Directory -Force $ThuMucSkill | Out-Null
$noiSkill = @(Get-ChildItem (Join-Path $Goc 'skills') -Directory | ForEach-Object { @{ Ten = $_.Name; Dich = $_.FullName } })
$noiSkill += @{ Ten = 'explainer-video'; Dich = (Join-Path $CongCu 'explainer-video\skills\explainer-video') }
$noiSkill += @{ Ten = 'seek2mp4'; Dich = (Join-Path $CongCu 'seek2mp4\skills\seek2mp4') }
if (-not $BoStickman) {
    $noiSkill += @{ Ten = 'directing-stickman-videos'; Dich = (Join-Path $CongCu 'stickman-video-director\skills\directing-stickman-videos') }
}
foreach ($k in $noiSkill) {
    $cho = Join-Path $ThuMucSkill $k.Ten
    if (Test-Path $cho) { Write-Host "  giữ nguyên $($k.Ten) (đã có sẵn)"; continue }
    New-Item -ItemType Junction -Path $cho -Target $k.Dich | Out-Null
    Write-Host "  đã nối     $($k.Ten)"
}

if (-not $KhongGhiBienMoiTruong) {
    [Environment]::SetEnvironmentVariable('VIDEO_KHO', $Kho, 'User')
    [Environment]::SetEnvironmentVariable('VIDEO_BO_CONG_CU', $Goc, 'User')
}

# --- 6. Kiểm tra máy dựng hình
Write-Buoc 'Kiểm tra seek2mp4'
node (Join-Path $CongCu 'seek2mp4\dist\cli.js') setup | Out-Host
if ($LASTEXITCODE -ne 0) { Write-Host 'seek2mp4 chưa sẵn sàng, làm theo hướng dẫn nó in ở trên. Các công cụ khác vẫn dùng được.' }

Write-Host "`nXONG. Công cụ và video nằm ở: $Kho"
Write-Host 'Đừng xóa hay di chuyển thư mục repo này, vì skill đang nối tới đây.'
Write-Host 'Đóng Claude Code, mở lại rồi nhắn: "Làm giúp tôi một video TikTok 20 giây về ..."'
exit 0
