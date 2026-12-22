"""Đổi giọng ca sĩ trong một bài nhạc thành giọng mẫu: tách lời -> đổi giọng -> ghép lại nhạc nền.
  hat.py <bai_nhac> <giong_mau.wav> <thu_muc_ra> [--tu 0] [--dai 60] [--nang 0]
  --tu/--dai: chỉ làm một đoạn (giây); --nang: nâng/hạ lời bao nhiêu nửa cung (nhạc nền giữ nguyên, nên chỉ dùng 0 hoặc ±12)
"""
import argparse
import os
import subprocess
import sys
from pathlib import Path

import librosa
import numpy as np
import onnxruntime as ort
import soundfile as sf
import torch

GOC = Path(__file__).parent
UVR = GOC / "uvr" / "Kim_Vocal_2.onnx"
SR, N_FFT, HOP, DIM_F, DIM_T, BU = 44100, 7680, 1024, 3072, 256, 1.009   # tham số của Kim_Vocal_2
BUOC = 40


def tach_loi(mix: np.ndarray) -> np.ndarray:
    """mix (2, n) -> lời (2, n)."""
    phien = ort.InferenceSession(str(UVR), providers=["CPUExecutionProvider"])
    ten = phien.get_inputs()[0].name
    cua = torch.hann_window(N_FFT, periodic=True)
    khung, le = HOP * (DIM_T - 1), N_FFT // 2
    buoc = khung - 2 * le
    n = mix.shape[1]
    dem = np.pad(mix, ((0, 0), (le, khung + le)))
    ra, nang = np.zeros_like(dem), np.zeros(dem.shape[1])
    tam = np.hanning(khung + 2)[1:-1]
    for i in range(0, n + le, buoc // 2):
        x = dem[:, i:i + khung]
        if x.shape[1] < khung:
            x = np.pad(x, ((0, 0), (0, khung - x.shape[1])))
        s = torch.stft(torch.from_numpy(x.astype(np.float32)), N_FFT, HOP, window=cua, center=True, return_complex=True)
        f = torch.view_as_real(s).permute(0, 3, 1, 2).reshape(1, 4, N_FFT // 2 + 1, DIM_T)[:, :, :DIM_F]
        y = torch.from_numpy(phien.run(None, {ten: f.numpy()})[0])
        y = torch.cat([y, torch.zeros(1, 4, N_FFT // 2 + 1 - DIM_F, DIM_T)], 2).reshape(2, 2, -1, DIM_T)
        w = torch.istft(torch.view_as_complex(y.permute(0, 2, 3, 1).contiguous()), N_FFT, HOP, window=cua, center=True, length=khung).numpy()
        m = min(khung, dem.shape[1] - i)
        ra[:, i:i + m] += w[:, :m] * tam[:m]
        nang[i:i + m] += tam[:m]
    return (ra / np.maximum(nang, 1e-6))[:, le:le + n] * BU


def rms(x: np.ndarray) -> float:
    return float(np.sqrt(np.mean(x ** 2)) + 1e-9)


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("bai"), p.add_argument("mau"), p.add_argument("ra")
    p.add_argument("--tu", type=float, default=0), p.add_argument("--dai", type=float)
    p.add_argument("--nang", type=int, default=0)
    a = p.parse_args()
    ra = Path(a.ra).resolve()
    ra.mkdir(parents=True, exist_ok=True)
    mix, _ = librosa.load(a.bai, sr=SR, mono=False, offset=a.tu, duration=a.dai)
    mix = np.stack([mix, mix]) if mix.ndim == 1 else mix
    loi = tach_loi(mix)
    nhac = mix - loi
    sf.write(ra / "loi_goc.wav", loi.mean(0), SR)
    sf.write(ra / "nhac_nen.wav", nhac.T, SR)
    print(f"tach xong: loi {rms(loi):.3f}, nhac {rms(nhac):.3f}", flush=True)
    (ra / "vc").mkdir(exist_ok=True)
    for cu in (ra / "vc").glob("*.wav"):
        cu.unlink()
    env = {k: v for k, v in os.environ.items() if k != "HF_HUB_OFFLINE"}
    subprocess.run([sys.executable, "inference.py", "--source", str(ra / "loi_goc.wav"), "--target", str(Path(a.mau).resolve()),
                    "--output", str(ra / "vc"), "--diffusion-steps", str(BUOC), "--f0-condition", "True",
                    "--semi-tone-shift", str(a.nang), "--fp16", "True"], cwd=GOC / "seed-vc", env=env, check=True)
    moi, _ = librosa.load(next((ra / "vc").glob("*.wav")), sr=SR)
    n = min(len(moi), nhac.shape[1])
    moi = moi[:n] * rms(loi.mean(0)) / rms(moi)
    sf.write(ra / "loi_moi.wav", moi, SR)
    tron = nhac[:, :n] + moi
    tron = tron * min(1.0, 0.97 / np.abs(tron).max())
    ten = ra / f"{Path(a.bai).stem}__giong-moi.mp3"
    sf.write(ten, tron.T, SR, format="MP3")
    print("XONG", ten)


if __name__ == "__main__":
    main()
