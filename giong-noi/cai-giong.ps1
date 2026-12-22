# Cài phần giọng nói. Thêm -CaHat để cài luôn phần hát.
param([switch]$CaHat)
$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'
$G = $PSScriptRoot
function Invoke-Lenh([string]$MoTa, [scriptblock]$Lenh) {
    Write-Host "`n== $MoTa"
    & $Lenh | Out-Host
    if ($LASTEXITCODE -ne 0) { throw "$MoTa bị lỗi (mã $LASTEXITCODE)" }
}
function New-MoiTruong([string]$Noi) {
    if (Test-Path "$Noi\Scripts\python.exe") { return }
    if (-not (Get-Command py -ErrorAction SilentlyContinue)) { throw 'Thiếu Python 3.11. Chạy: winget install --id Python.Python.3.11 -e' }
    Invoke-Lenh "Tạo môi trường $(Split-Path $Noi -Leaf)" { py -3.11 -m venv $Noi }
}
if (-not (Get-Command nvidia-smi -ErrorAction SilentlyContinue)) { throw 'Không thấy card NVIDIA. Phần giọng nói cần card NVIDIA.' }

# --- Đọc chữ: OmniVoice
New-MoiTruong "$G\venv"
$py = "$G\venv\Scripts\python.exe"
Invoke-Lenh 'Cài PyTorch' { & $py -m pip install -q torch==2.8.0 torchaudio==2.8.0 --index-url https://download.pytorch.org/whl/cu128 }
Invoke-Lenh 'Cài OmniVoice' { & $py -m pip install -q -r "$G\requirements.txt" }
$ma = "import sys; from huggingface_hub import snapshot_download as t; t('k2-fsa/OmniVoice', local_dir=sys.argv[1]); t('speechbrain/spkrec-ecapa-voxceleb', local_dir=sys.argv[2], allow_patterns=['embedding_model.ckpt'])"
Invoke-Lenh 'Tải mô hình đọc (khoảng 2,5 GB)' { & $py -c $ma "$G\model" "$G\ecapa" }

# --- Hát: Seed-VC
if ($CaHat) {
    if (-not (Test-Path "$G\seed-vc\.git")) {
        Invoke-Lenh 'Tải Seed-VC' { git clone https://github.com/Plachtaa/seed-vc.git "$G\seed-vc" }
        Invoke-Lenh 'Chọn phiên bản Seed-VC' { git -C "$G\seed-vc" -c advice.detachedHead=false checkout -q 51383ef }
    }
    New-MoiTruong "$G\venv-hat"
    $ph = "$G\venv-hat\Scripts\python.exe"
    Invoke-Lenh 'Cài PyTorch cho phần hát' { & $ph -m pip install -q torch==2.4.0 torchvision==0.19.0 torchaudio==2.4.0 --index-url https://download.pytorch.org/whl/cu124 }
    # requirements của Seed-VC đòi bản torch khác, bỏ các dòng đó để giữ bản có GPU vừa cài
    $loc = Join-Path $env:TEMP 'seed-vc-req.txt'
    Get-Content "$G\seed-vc\requirements.txt" | Where-Object { $_ -notmatch '^\s*(--|torch|torchvision|torchaudio)(\s|=|<|>|-|$)' } | Set-Content $loc -Encoding ASCII
    Invoke-Lenh 'Cài thư viện Seed-VC' { & $ph -m pip install -q -r $loc onnxruntime accelerate==1.2.1 }
    Invoke-Lenh 'Kiểm GPU cho phần hát' { & $ph -c "import torch,sys; print(torch.__version__); sys.exit(0 if torch.cuda.is_available() else 1)" }
    if (-not (Test-Path "$G\uvr\Kim_Vocal_2.onnx")) {
        Write-Host "`n== Tải mô hình tách lời"
        New-Item -ItemType Directory -Force "$G\uvr" | Out-Null
        $tam = "$G\uvr\Kim_Vocal_2.tai"
        Invoke-WebRequest 'https://github.com/TRvlvr/model_repo/releases/download/all_public_uvr_models/Kim_Vocal_2.onnx' -OutFile $tam -UseBasicParsing
        if ((Get-FileHash $tam).Hash -ne 'CE74EF3B6A6024CE44211A07BE9CF8BC6D87728CC852A68AB34EB8E58CDE9C8B') { Remove-Item $tam; throw 'File mô hình tách lời tải về không khớp, chạy lại.' }
        Move-Item $tam "$G\uvr\Kim_Vocal_2.onnx"
    }
}
Write-Host "`nXONG. Chạy .\mo-giong.ps1 để thu giọng mẫu."
exit 0
