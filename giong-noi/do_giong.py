"""Đo độ giống giọng (ECAPA-TDNN). Nạp trọng số weights_only, không chạy mã trong checkpoint."""
from pathlib import Path

import numpy as np
import torch
import torchaudio
from speechbrain.lobes.features import Fbank
from speechbrain.lobes.models.ECAPA_TDNN import ECAPA_TDNN

TRONG_SO = Path(__file__).parent / "ecapa" / "embedding_model.ckpt"


class DoGiong:
    def __init__(self) -> None:
        self.fbank = Fbank(n_mels=80)
        self.mang = ECAPA_TDNN(
            80, lin_neurons=192, channels=[1024, 1024, 1024, 1024, 3072],
            kernel_sizes=[5, 3, 3, 3, 1], dilations=[1, 2, 3, 4, 1], attention_channels=128,
        )
        self.mang.load_state_dict(torch.load(TRONG_SO, map_location="cpu", weights_only=True))
        self.mang.eval()

    @torch.no_grad()
    def vet(self, wav: np.ndarray, sr: int) -> np.ndarray:
        x = torch.from_numpy(np.asarray(wav, dtype=np.float32))[None]
        f = self.fbank(torchaudio.functional.resample(x, sr, 16000))
        v = self.mang(f - f.mean(dim=1, keepdim=True)).squeeze().numpy()
        return v / np.linalg.norm(v)


def giong_nhau(a: np.ndarray, b: np.ndarray) -> float:
    return float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b)))
