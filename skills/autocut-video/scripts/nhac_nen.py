"""Sinh nhac nen khong ban quyen ngay tren may (numpy) — dung lam nhac tam cho autocut.

KHONG phai nhac hay. Muc dich: co mot ban 100% sach ve phap ly de video hoan chinh,
va de cat canh khop nhip tuyet doi vi nhac va nhip do cung mot cho sinh ra.
Dang TikTok that thi nen thay bang nhac trending trong app.

Cau truc: 4-on-the-floor + hi-hat 8th + bass + pad hop am.
Vong hop am mac dinh Am - F - C - G (buon nhe, hop canh du lich).
"""
import argparse

import numpy as np
import soundfile as sf

SR = 44100

# ten not -> tan so (A4 = 440)
def f(n, octave=3):
    idx = {'C': -9, 'D': -7, 'E': -5, 'F': -4, 'G': -2, 'A': 0, 'B': 2}[n[0]]
    if len(n) > 1:
        idx += 1 if n[1] == '#' else -1
    return 440.0 * 2 ** ((idx + (octave - 4) * 12) / 12)


CHORDS = {           # (bac 1, bac 3, bac 5)
    'Am': ('A', 'C', 'E'),
    'F':  ('F', 'A', 'C'),
    'C':  ('C', 'E', 'G'),
    'G':  ('G', 'B', 'D'),
    'Dm': ('D', 'F', 'A'),
    'Em': ('E', 'G', 'B'),
}


def env(n, a=0.005, d=0.25, sr=SR):
    """Bao bien tan cong - suy giam don gian."""
    t = np.arange(n) / sr
    e = np.exp(-t / d)
    na = max(1, int(a * sr))
    e[:na] *= np.linspace(0, 1, na)
    return e


def kick(n):
    t = np.arange(n) / SR
    fr = 120 * np.exp(-t / 0.045) + 45
    return np.sin(2 * np.pi * np.cumsum(fr) / SR) * env(n, d=0.16)


def clap(n, rng):
    return rng.standard_normal(n) * env(n, d=0.09) * 0.7


def hat(n, rng):
    return rng.standard_normal(n) * env(n, a=0.001, d=0.028) * 0.35


def bass(n, freq):
    t = np.arange(n) / SR
    # gan giong saw: cong vai hoa am le
    y = sum(np.sin(2 * np.pi * freq * k * t) / k for k in (1, 2, 3, 4))
    return y * env(n, a=0.008, d=0.5) * 0.5


def pad(n, freqs):
    t = np.arange(n) / SR
    y = np.zeros(n)
    for fr in freqs:
        y += np.sin(2 * np.pi * fr * t) + 0.35 * np.sin(2 * np.pi * fr * 2 * t)
    e = np.minimum(1.0, np.linspace(0, 6, n)) * np.exp(-t / (n / SR * 1.6))
    return y / len(freqs) * e * 0.45


def add(buf, sig, at):
    i = int(at * SR)
    j = min(len(buf), i + len(sig))
    if i < len(buf):
        buf[i:j] += sig[:j - i]


def main():
    a = argparse.ArgumentParser()
    a.add_argument('--ra', required=True)
    a.add_argument('--bpm', type=float, default=120.0)
    a.add_argument('--dai', type=float, default=20.0)
    a.add_argument('--vong', default='Am,F,C,G', help='vong hop am, moi hop 1 o nhip')
    a.add_argument('--kieu', default='edm', choices=('edm', 'phong-su'),
                   help='edm = kick/clap/hat day du (TikTok); '
                        'phong-su = chi pad + bass + nhip nhe (kieu Vox)')
    p = a.parse_args()

    spb = 60.0 / p.bpm           # giay / phach
    bar = spb * 4                # 1 o nhip 4/4
    n = int(p.dai * SR)
    buf = np.zeros(n)
    rng = np.random.default_rng(7)
    prog = [c.strip() for c in p.vong.split(',')]

    nbar = int(np.ceil(p.dai / bar))
    for b in range(nbar):
        t0 = b * bar
        ch = prog[b % len(prog)]
        notes = CHORDS[ch]

        ps = p.kieu == 'phong-su'
        add(buf, pad(int(bar * SR), [f(x, 4) for x in notes]) * (1.5 if ps else 1.0), t0)

        for beat in range(4):
            tb = t0 + beat * spb
            if tb >= p.dai:
                break
            if ps:
                # phong su: chi nhip nhe o phach 1 va 3, khong clap khong hat.
                # De trong cho hinh anh va loi binh, khong keo tai nguoi xem.
                if beat in (0, 2):
                    add(buf, kick(int(0.20 * SR)) * 0.55, tb)
                if beat == 0:
                    add(buf, bass(int(bar * 0.9 * SR), f(notes[0], 2)) * 0.8, tb)
            else:
                add(buf, kick(int(0.22 * SR)), tb)
                if beat in (1, 3):
                    add(buf, clap(int(0.13 * SR), rng), tb)
                add(buf, hat(int(0.05 * SR), rng), tb)
                add(buf, hat(int(0.05 * SR), rng), tb + spb / 2)
                # bass: goc o phach 0,2 - bac 5 o phach 1,3
                root = f(notes[0] if beat in (0, 2) else notes[2], 2)
                add(buf, bass(int(spb * 0.9 * SR), root), tb)

    # chuan hoa + fade
    buf /= max(1e-9, np.abs(buf).max())
    buf *= 0.89
    fo = int(1.2 * SR)
    if len(buf) > fo:
        buf[-fo:] *= np.linspace(1, 0, fo)
    fi = int(0.05 * SR)
    buf[:fi] *= np.linspace(0, 1, fi)

    sf.write(p.ra, buf.astype('float32'), SR)
    print('nhac: %s  %.1fs  %.0f BPM  vong %s'
          % (p.ra, len(buf) / SR, p.bpm, ' - '.join(prog)))


if __name__ == '__main__':
    main()
