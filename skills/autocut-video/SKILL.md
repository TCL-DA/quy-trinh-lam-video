---
name: autocut-video
description: Ghép ảnh và video thành một clip dọc cắt theo nhịp nhạc (kiểu autocut của CapCut) để đăng TikTok/Reels/Shorts. Dùng khi người dùng nói "ghép video", "làm video từ ảnh", "cắt theo nhạc", "autocut", "dựng clip đăng TikTok", "video đi phượt", "làm reels", hoặc đưa một thư mục ảnh/video kèm file nhạc. Chạy hoàn toàn trên máy bằng ffmpeg + librosa — KHÔNG tốn token cho nội dung video. KHÁC với skill `video-editing-skill` (cắt/phụ đề/overlay cho MỘT video có sẵn).
allowed-tools: Read, Write, Edit, Bash, Glob
---

# Autocut — ghép ảnh/video theo nhịp nhạc

Ra clip **dọc 1080×1920, 30fps**, cắt cảnh đúng vào nhịp nhạc.

## Chạy

```bash
python scripts/autocut.py \
  --media "D:/Anh/DiPhuot" \
  --nhac  "D:/Nhac/bai.mp3" \
  --ra    "D:/Anh/DiPhuot/reels.mp4" \
  --dai 15
```

| Tham số | Ý nghĩa |
|---|---|
| `--media` | thư mục ảnh + video (quét cả thư mục con) |
| `--nhac` | file nhạc `.mp3` `.m4a` `.wav` |
| `--ra` | file kết quả `.mp4` |
| `--dai` | độ dài giây, mặc định 15 |
| `--beats-per-cut` | 2 = cắt mỗi 2 nhịp (mặc định). 1 = cắt dồn dập, 4 = thong thả |
| `--nhac-tu` | bỏ qua intro, bắt đầu từ giây thứ mấy — **dùng thường xuyên**, đoạn hay của bài thường không ở đầu |
| `--seed` | đổi số để xáo lại thứ tự cảnh |
| `--xen-ke` | xen kẽ video/ảnh — **nên bật luôn**, xáo ngẫu nhiên hay dồn 5–6 ảnh tĩnh liên tiếp, xem rất chán |
| `--bpm` | dùng khi KHÔNG có nhạc: cắt đều theo nhịp cho trước (mặc định 120) |

`--nhac` **không bắt buộc**. Bỏ trống thì video ra không tiếng, cắt đều theo `--bpm` —
hợp với TikTok vì nhạc trending thường gắn trong app lúc đăng. Chọn `--bpm` khớp tempo
bài định dùng (tra ở tunebat.com) là cảnh vẫn rơi đúng nhịp.

## Phong cách

| `--phong-cach` | Hình | Nhịp | Dùng cho |
|---|---|---|---|
| `tiktok` (mặc định) | zoom punch đầu mỗi cảnh, flash trắng mỗi 4 cảnh, bão hoà +12% | 2 nhịp/cảnh | montage bắt mắt |
| `vox` | grade trầm ngả lạnh (bão hoà −20%), vignette, Ken Burns mạnh hơn, thẻ tiêu đề | 4 nhịp/cảnh | phóng sự, kể chuyện |

`--tieu-de "LEN DUONG" --phu-de "..."` chèn thẻ mở đầu chữ sans đậm trên nền tối.

⚠️ **Không phải Vox thật.** Vox sống bằng typography động và animation bản đồ — ffmpeg
không làm được. Đây chỉ là grade + nhịp + thẻ chữ mang hơi hướng đó. Muốn thật thì cần
After Effects hoặc Remotion.

## Nhạc nền tự sinh — `scripts/nhac_nen.py`

Không có nhạc thì sinh ngay trên máy, sạch bản quyền:

```bash
python scripts/nhac_nen.py --ra nen.wav --bpm 120 --dai 26 --vong "Am,F,C,G" --kieu edm
python scripts/nhac_nen.py --ra nen.wav --bpm 90  --dai 30 --vong "Am,F,C,G" --kieu phong-su
```

`edm` = kick + clap + hi-hat đầy đủ · `phong-su` = chỉ pad + bass + nhịp nhẹ ở phách 1 và 3.

⚠️ **Nhạc thưa bị dò nửa tempo.** Bản `phong-su` 90 BPM chỉ đánh kick ở phách 1 và 3,
librosa đọc thành **45 BPM** → cảnh dài gấp đôi (5,3 giây, chỉ dùng 4/32 file). Với nhạc
thưa phải hạ `--beats-per-cut` xuống **1**. Luôn xem dòng `tempo ~xx BPM` script in ra;
lệch một nửa so với BPM đã đặt là dính bẫy này.

⚠️ Đây là **nhạc máy sinh, không hay**. Mục đích là có bản sạch pháp lý để video hoàn
chỉnh. Đăng TikTok thật thì thay bằng nhạc trending trong app.

## 🐞 Bẫy tự gây: dùng giá trị mặc định làm sentinel

`--beats-per-cut` từng mặc định `2`, và code dùng chính số `2` để đoán "người dùng chưa
chỉnh tay" rồi đè theo phong cách. Kết quả: gõ `--beats-per-cut 2` thì bị đè thành 4,
lệnh không có tác dụng mà không báo lỗi gì. **Sentinel phải là `None`**, đừng bao giờ
lấy một giá trị hợp lệ làm dấu hiệu "chưa đặt".

## Phụ thuộc

- **ffmpeg 9.0** — `winget install Gyan.FFmpeg`
- **librosa** — dò nhịp

⚠️ winget sửa `PATH` nhưng **shell đang chạy không thấy**. Script tự dò `ffmpeg.exe`
trong `%LOCALAPPDATA%\Microsoft\WinGet\Packages` nên không cần khởi động lại terminal.
Gọi `ffmpeg` trực tiếp từ Bash thì phải tự thêm PATH.

## Chi phí token — gần như bằng không

Video **không đi qua model**, ffmpeg chạy trên máy. Clip 10 giây hay 10 phút tốn token
như nhau, chỉ vài nghìn cho câu lệnh.

Chỗ tốn là khi **xem** cảnh quay để chọn khoảnh khắc: mỗi khung hình ~1.000–1.500 token.
Lướt 40 khung ≈ 50.000 token. Hỏi người dùng trước khi làm việc đó.

## ⚠️ Ảnh HEIC của iPhone — hai bẫy liên tiếp

**Bẫy 1:** `-loop 1` không dùng được với HEIC → `Option loop not found`. HEIC đi qua
demuxer khác `image2`.

**Bẫy 2:** thêm `-vf` vào lệnh đọc HEIC thì lỗi
*"Simple and complex filtering cannot be used together for the same stream"* — ffmpeg
giải mã HEIC bằng filtergraph phức tạp sẵn (ghép tile HEIF).

Cách chạy được: **giải mã trần ra PNG trước**, không kèm bất kỳ `-vf` nào, rồi mới lọc
và Ken Burns ở lệnh thứ hai. Tiện thể xử lý luôn hướng ảnh và color profile lạ.

## ⚠️ Bẫy `zoompan` — đã mắc và đã sửa

`zoompan` phát **`d` khung cho MỖI khung đầu vào**. Viết `-loop 1 -t 1.0` thì đầu vào đã
có 30 khung, nhân với `d=30` nữa → cảnh 1 giây ra **25 giây / 750 khung**.

Cách đúng: `-loop 1` **không kèm `-t`**, để zoompan nở khung đầu tiên thành `n` khung,
rồi chặn bằng `-frames:v n`.

## Vì sao phải chuẩn hoá từng đoạn

`concat` demuxer đòi mọi đoạn **cùng codec, cùng độ phân giải, cùng SAR, cùng fps**.
Lệch một thứ là video hỏng hoặc dừng giữa chừng. Script ép tất cả về
`1080x1920 / 30fps / SAR 1:1 / yuv420p` trước khi nối — đừng bỏ bước này.

## Cách làm

1. `librosa.beat.beat_track` → danh sách mốc nhịp
2. Gom theo `--beats-per-cut` → các ô cắt
3. Video: cắt một đoạn ngẫu nhiên, **tránh 0,5 giây đầu và cuối** (hay rung tay lúc bấm quay)
4. Ảnh: Ken Burns, phóng chậm 1.0 → 1.12
5. Nối, ghép nhạc, fade out 0,8 giây cuối

## Tự kiểm kết quả

Cách kiểm không tốn token — đo độ sáng từng giây bằng chính ffmpeg, phát hiện khung đen/hỏng:

```bash
ffmpeg -v error -i out.mp4 -vf "fps=1,signalstats,metadata=print:file=-" -f null - | grep YAVG
```

Y nằm ngoài khoảng ~25–230 là cảnh quá tối hoặc cháy sáng.

## Còn thiếu

- Chưa có chuyển cảnh (cut thẳng). Muốn fade/slide thì phải dùng `xfade`, và **`xfade`
  không dùng được với `concat -c copy`** — phải dựng lại bằng filter_complex.
- Chưa lọc cảnh mờ/rung. Muốn lọc thì đo độ nét bằng `cv2.Laplacian().var()`, chạy trên
  máy nên không tốn token.
- Chưa có phụ đề. Cần `openai-whisper` — xem skill `video-editing-skill`.
