# Phần dùng chung, các script khác tự gọi
$ErrorActionPreference = 'Stop'
$env:PYTHONUTF8 = '1'
$env:USE_HUB_KERNELS = 'NO'   # không có dòng này transformers sẽ đòi tải thêm mã từ mạng
$env:GRADIO_ANALYTICS_ENABLED = 'False'
if (-not $env:GIONG_KHO) {
    $kho = if ($env:VIDEO_KHO) { $env:VIDEO_KHO } else { Join-Path $HOME 'Videos\lam-video' }
    $env:GIONG_KHO = Join-Path $kho 'giong'
}
