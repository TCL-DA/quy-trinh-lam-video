"""Autocut: ghep anh + video thanh 1 clip doc theo nhip nhac (kieu CapCut autocut).

Chay HOAN TOAN tren may, khong gui gi ra ngoai, khong ton token cho noi dung video.

Cach lam:
  1. librosa do nhip (beat) cua file nhac -> danh sach moc thoi gian
  2. gom beat thanh cac o cat: mac dinh 2 beat / canh (chinh bang --beats-per-cut)
  3. moi o lay 1 nguon: video thi cat 1 doan, anh thi cho zoom cham (Ken Burns)
  4. chuan hoa TAT CA ve cung do phan giai / fps / SAR roi noi lai
  5. ghep nhac, fade out cuoi

Vi sao phai chuan hoa tung doan: concat demuxer cua ffmpeg doi moi doan CUNG codec,
cung do phan giai, cung SAR va cung fps. Lech mot thu la ra video hong hoac dung giua chung.
"""
import argparse
import json
import os
import random
import shutil
import subprocess
import sys
import tempfile

VIDEO_EXT = {'.mp4', '.mov', '.m4v', '.avi', '.mkv', '.webm'}
IMAGE_EXT = {'.jpg', '.jpeg', '.png', '.heic', '.webp', '.bmp'}


def find_ffmpeg():
    """winget sua PATH nhung shell dang chay khong thay -> phai tu do."""
    for name in ('ffmpeg', 'ffprobe'):
        if shutil.which(name) is None:
            break
    else:
        return shutil.which('ffmpeg'), shutil.which('ffprobe')
    base = os.path.expandvars(
        r'%LOCALAPPDATA%\Microsoft\WinGet\Packages')
    for root, _, files in os.walk(base):
        if 'ffmpeg.exe' in files and 'ffprobe.exe' in files:
            return os.path.join(root, 'ffmpeg.exe'), os.path.join(root, 'ffprobe.exe')
    sys.exit('DUNG: khong tim thay ffmpeg. Cai bang: winget install Gyan.FFmpeg')


FFMPEG, FFPROBE = find_ffmpeg()


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8',
                       errors='replace')
    if r.returncode != 0:
        sys.exit('DUNG: ffmpeg loi\n' + ' '.join(str(c) for c in cmd[:6]) +
                 ' ...\n' + (r.stderr or '')[-1200:])
    return r


def duration_of(path):
    r = run([FFPROBE, '-v', 'error', '-show_entries', 'format=duration',
             '-of', 'json', path])
    try:
        return float(json.loads(r.stdout)['format']['duration'])
    except Exception:
        return 0.0


def beats(music, bpc):
    import librosa
    y, sr = librosa.load(music, mono=True)
    tempo, frames = librosa.beat.beat_track(y=y, sr=sr, units='frames')
    times = librosa.frames_to_time(frames, sr=sr)
    tempo = float(tempo) if not hasattr(tempo, '__len__') else float(tempo[0])
    return tempo, [float(t) for t in times[::bpc]]


def collect(folder):
    vids, imgs = [], []
    for r, _, fs in os.walk(folder):
        for f in sorted(fs):
            e = os.path.splitext(f)[1].lower()
            p = os.path.join(r, f)
            if e in VIDEO_EXT:
                vids.append(p)
            elif e in IMAGE_EXT:
                imgs.append(p)
    return vids, imgs


# chuan hoa: doc 1080x1920, 30fps, SAR 1:1, khong tieng
VF_VIDEO = ('scale=1080:1920:force_original_aspect_ratio=increase,'
            'crop=1080:1920,setsar=1,fps=30,format=yuv420p')

FONT = 'C\\:/Windows/Fonts/arialbd.ttf'

# --- phong cach ---------------------------------------------------------
# 'tiktok': cu dam vao nhip - zoom punch dau moi canh, thinh thoang flash trang
# 'vox'   : trầm, cham, mau ngả lanh, vignette - kieu phong su Vox
STYLE = {
    'tiktok': {
        'grade': 'eq=saturation=1.12:contrast=1.05',
        'punch': True,
        'flash_moi': 4,          # cu 4 canh thi flash 1 lan
        'vignette': None,
        'beats_default': 2,
    },
    'vox': {
        'grade': ('eq=saturation=0.80:contrast=1.08:gamma=0.97,'
                  'colorbalance=rs=-0.04:gs=-0.01:bs=0.06'),
        'punch': False,
        'flash_moi': 0,
        'vignette': 'vignette=PI/4.5',
        'beats_default': 4,      # cat thua hon, cho nguoi xem kip nhin
    },
}


def hau_ky(st, idx):
    """Chuoi filter gan sau phan chuan hoa, chung cho ca anh lan video."""
    parts = []
    if st['grade']:
        parts.append(st['grade'])
    if st['vignette']:
        parts.append(st['vignette'])
    if st['flash_moi'] and idx % st['flash_moi'] == 0 and idx > 0:
        parts.append('fade=t=in:st=0:d=0.07:color=white')
    parts.append('format=yuv420p')
    return ',' + ','.join(parts)


def punch(n):
    """Zoom giat vao dau canh roi ve binh thuong — cu danh trung nhip."""
    k = min(8, max(2, n // 4))
    return ("zoompan=z='if(lt(on,%d),1.12-0.12*on/%d,1)':d=1:"
            "x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s=1080x1920:fps=30" % (k, k))


def seg_from_video(src, dur, out, seed, st=None, idx=0):
    st = st or STYLE['tiktok']
    total = duration_of(src)
    if total <= 0:
        return False
    # tranh 0.5s dau/cuoi (hay bi rung tay khi bam quay)
    lo, hi = 0.5, max(0.5, total - dur - 0.5)
    start = random.Random(seed).uniform(lo, hi) if hi > lo else 0
    vf = VF_VIDEO
    if st['punch']:
        vf += ',' + punch(int(dur * 30))
    vf += hau_ky(st, idx)
    run([FFMPEG, '-y', '-loglevel', 'error', '-ss', '%.3f' % start,
         '-t', '%.3f' % dur, '-i', src, '-an', '-vf', vf,
         '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', out])
    return True


def title_card(text, sub, dur, out):
    """The tieu de mo dau kieu Vox: chu sans dam tren nen den."""
    n = int(dur * 30)
    t = text.replace(':', r'\:').replace("'", '')
    s = sub.replace(':', r'\:').replace("'", '')
    vf = ("drawtext=fontfile='%s':text='%s':fontcolor=white:fontsize=92:"
          "x=(w-tw)/2:y=(h-th)/2-70:alpha='min(1,t*3)',"
          "drawtext=fontfile='%s':text='%s':fontcolor=0xE8B33C:fontsize=44:"
          "x=(w-tw)/2:y=(h-th)/2+60:alpha='min(1,max(0,(t-0.3)*3))',"
          "format=yuv420p" % (FONT, t, FONT, s))
    run([FFMPEG, '-y', '-loglevel', 'error', '-f', 'lavfi',
         '-i', 'color=c=0x101418:s=1080x1920:r=30', '-vf', vf,
         '-frames:v', str(n), '-c:v', 'libx264', '-preset', 'veryfast',
         '-crf', '20', out])
    return True


def seg_from_image(src, dur, out, seed, tmp, st=None, idx=0):
    st = st or STYLE['tiktok']
    """Ken Burns: phong to cham 1.0 -> 1.12 trong suot canh.

    BAY 1: '-loop 1' KHONG dung duoc voi anh HEIC cua iPhone
    ("Option loop not found") vi HEIC dung demuxer khac image2.
    -> luon chuyen ve PNG tam truoc. Tien the xu ly luon huong anh
    va color profile la cua iPhone.

    BAY 2: zoompan phat 'd' khung cho MOI khung dau vao. Neu dung
    '-loop 1 -t <dur>' thi dau vao da co dur*30 khung, nhan voi d=30 nua
    -> doan 1 giay ra 25 giay (da do duoc: 750 khung thay vi 30).
    Cach dung: '-loop 1' KHONG kem -t, chan bang '-frames:v n'.
    """
    # BAY 3: anh HEIC duoc ffmpeg giai ma qua filtergraph phuc tap (ghep tile HEIF),
    # nen KHONG kem duoc '-vf' o cung lenh:
    #   "Simple and complex filtering cannot be used together for the same stream"
    # -> giai ma tran ra PNG truoc, moi loc o buoc sau.
    png = os.path.join(tmp, 'src%s.png' % seed)
    run([FFMPEG, '-y', '-loglevel', 'error', '-i', src, '-frames:v', '1', png])

    n = max(2, int(round(dur * 30)))
    # Vox: phong manh hon va cham hon; TikTok: nhe, vi da co punch
    het = 1.22 if not st['punch'] else 1.12
    z = ("zoompan=z='min(1+%.2f*on/%d,%.2f)':d=%d:x='iw/2-(iw/zoom/2)':"
         "y='ih/2-(ih/zoom/2)':s=1080x1920:fps=30"
         % (het - 1, n, het, n))
    vf = ('scale=2160:3840:force_original_aspect_ratio=increase,crop=2160:3840,'
          + z + ',setsar=1' + hau_ky(st, idx))
    run([FFMPEG, '-y', '-loglevel', 'error', '-loop', '1', '-i', png,
         '-vf', vf, '-frames:v', str(n),
         '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', out])
    os.remove(png)
    return True


def main():
    a = argparse.ArgumentParser()
    a.add_argument('--media', required=True, help='thu muc chua anh/video')
    a.add_argument('--nhac', default=None,
                   help='file nhac (.mp3/.m4a/.wav). Bo trong -> cat theo --bpm, video khong tieng')
    a.add_argument('--bpm', type=float, default=120.0,
                   help='dung khi khong co --nhac; nhac TikTok pho bien 90-130 BPM')
    a.add_argument('--ra', required=True, help='file video ket qua .mp4')
    a.add_argument('--dai', type=float, default=15.0, help='do dai giay (mac dinh 15)')
    a.add_argument('--beats-per-cut', type=int, default=None,
                   help='so nhip moi canh. Bo trong -> theo phong cach '
                        '(tiktok 2, vox 4)')
    a.add_argument('--nhac-tu', type=float, default=0.0,
                   help='bat dau nhac tu giay thu may (bo doan intro)')
    a.add_argument('--seed', type=int, default=7)
    a.add_argument('--xen-ke', action='store_true',
                   help='xen ke video/anh thay vi xao ngau nhien (nen bat)')
    a.add_argument('--phong-cach', default='tiktok', choices=sorted(STYLE),
                   help='tiktok = zoom punch + flash; vox = tram, cham, ngả lanh')
    a.add_argument('--tieu-de', default=None, help='the mo dau (chi phong cach vox)')
    a.add_argument('--phu-de', default='', help='dong nho duoi tieu de')
    p = a.parse_args()

    if not os.path.isdir(p.media):
        sys.exit('DUNG: khong co thu muc ' + p.media)
    if p.nhac and not os.path.exists(p.nhac):
        sys.exit('DUNG: khong co file nhac ' + p.nhac)

    st = STYLE[p.phong_cach]
    # BAY: truoc day mac dinh la 2 va dung chinh so 2 lam dau hieu "chua chinh tay"
    # -> nguoi dung go --beats-per-cut 2 thi bi de thanh 4. Phai dung sentinel None.
    if p.beats_per_cut is None:
        p.beats_per_cut = st['beats_default']

    vids, imgs = collect(p.media)
    nguon = vids + imgs
    if not nguon:
        sys.exit('DUNG: khong tim thay anh/video nao trong ' + p.media)
    print('nguon: %d video, %d anh | phong cach: %s | %d beat/canh'
          % (len(vids), len(imgs), p.phong_cach, p.beats_per_cut))

    if p.nhac:
        tempo, bt = beats(p.nhac, p.beats_per_cut)
        bt = [t for t in bt if t >= p.nhac_tu]
        print('tempo ~%.0f BPM, %d moc cat sau giay %.1f'
              % (tempo, len(bt), p.nhac_tu))
        if len(bt) < 3:
            sys.exit('DUNG: nhac qua ngan hoac khong do duoc nhip')
    else:
        # khong co nhac -> cat deu theo BPM cho truoc, video im lang.
        # Gan nhac trending trong app TikTok sau van khop neu chon dung BPM.
        buoc = 60.0 / p.bpm * p.beats_per_cut
        n = int(p.dai / buoc) + 2
        bt = [i * buoc for i in range(n)]
        tempo = p.bpm
        print('khong co nhac -> cat deu %.0f BPM, moi canh %.2fs (video im lang)'
              % (p.bpm, buoc))

    # cat thanh cac o trong pham vi do dai yeu cau
    t0 = bt[0]
    moc = [t for t in bt if t - t0 <= p.dai]
    if len(moc) < 3:
        moc = bt[:4]
    khoang = [(moc[i + 1] - moc[i]) for i in range(len(moc) - 1)]
    print('so canh: %d' % len(khoang))

    rnd = random.Random(p.seed)
    if p.xen_ke and vids and imgs:
        # Xao ngau nhien hay don 5-6 anh tinh lien tiep -> xem rat chan.
        # Xen ke video / anh cho nhip mat de chiu hon.
        a, b = vids[:], imgs[:]
        rnd.shuffle(a)
        rnd.shuffle(b)
        thutu = []
        while a or b:
            if a:
                thutu.append(a.pop())
            if b:
                thutu.append(b.pop())
    else:
        thutu = nguon[:]
        rnd.shuffle(thutu)

    tmp = tempfile.mkdtemp(prefix='autocut_')
    segs = []
    try:
        if p.tieu_de:
            tc = os.path.join(tmp, 'seg000_title.mp4')
            title_card(p.tieu_de, p.phu_de, min(2.0, khoang[0] * 2), tc)
            segs.append(tc)
            print('  the tieu de: "%s"' % p.tieu_de)
        for i, dur in enumerate(khoang):
            src = thutu[i % len(thutu)]
            out = os.path.join(tmp, 'seg%03d.mp4' % (i + 1))
            ok = (seg_from_video(src, dur, out, p.seed + i, st, i)
                  if os.path.splitext(src)[1].lower() in VIDEO_EXT
                  else seg_from_image(src, dur, out, p.seed + i, tmp, st, i))
            if ok:
                segs.append(out)
                print('  canh %2d  %.2fs  %s' % (i + 1, dur, os.path.basename(src)))
        if not segs:
            sys.exit('DUNG: khong dung duoc canh nao')

        lst = os.path.join(tmp, 'list.txt')
        with open(lst, 'w', encoding='utf-8') as f:
            for s in segs:
                f.write("file '%s'\n" % s.replace('\\', '/'))
        noi = os.path.join(tmp, 'noi.mp4')
        run([FFMPEG, '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0',
             '-i', lst, '-c', 'copy', noi])

        tong = duration_of(noi)
        if p.nhac:
            run([FFMPEG, '-y', '-loglevel', 'error', '-i', noi,
                 '-ss', '%.3f' % (moc[0] if p.nhac_tu == 0 else p.nhac_tu),
                 '-i', p.nhac,
                 '-map', '0:v', '-map', '1:a', '-shortest',
                 '-af', 'afade=t=out:st=%.2f:d=0.8' % max(0, tong - 0.8),
                 '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', p.ra])
        else:
            shutil.copy(noi, p.ra)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    print()
    print('XONG: %s  (%.2fs, %.1f MB)'
          % (p.ra, duration_of(p.ra), os.path.getsize(p.ra) / 1024 / 1024))


if __name__ == '__main__':
    main()
