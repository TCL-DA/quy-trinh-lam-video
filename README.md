# Quy trình làm video TikTok, YouTube bằng AI

Bộ công cụ giúp Claude Code làm video từ ý tưởng tới file MP4: viết kịch bản, dựng hình bằng code,
lồng tiếng Việt, cắt theo nhạc và đăng YouTube. Phần dựng hình chạy trên máy bạn, không tốn phí tạo video.

Quy trình có 6 bước: **Prompt → Style → 3D → Motion → Cut → Post**. Chi tiết ở [QUY-TRINH.md](QUY-TRINH.md).

## Máy cần có

- Windows 10/11, trống khoảng 5 GB ổ đĩa (chưa tính phần giọng nói và làm nhạc).
- [Claude Code](https://claude.com/claude-code).
- Git, Node.js từ 22.12, Python 3.11 trở lên, ffmpeg. Thiếu món nào bộ cài sẽ báo.
- Card NVIDIA giúp xuất video nhanh hơn. Phần nhái giọng thì bắt buộc phải có card NVIDIA.

## Cài đặt

Mở PowerShell:

```powershell
git clone https://github.com/TCL-DA/quy-trinh-lam-video.git
cd quy-trinh-lam-video
powershell -ExecutionPolicy Bypass -File .\cai-dat.ps1
```

Bộ cài làm các việc sau:

1. Kiểm tra phần mềm nền. Thêm `-TuCaiPhanMem` thì nó cài phần còn thiếu bằng winget.
2. Tải 3 công cụ mã nguồn mở, đúng phiên bản đã dùng, vào `Videos\lam-video\_cong-cu`.
3. Cài thư viện Node và Python.
4. Nối các skill vào `.claude\skills`. Skill trùng tên có sẵn trên máy bạn được giữ nguyên.

| Tùy chọn | Tác dụng |
|---|---|
| `-TuCaiPhanMem` | Tự cài Git, Node.js, Python, ffmpeg còn thiếu |
| `-Kho "D:\Video"` | Đổi nơi để công cụ và video |
| `-BoStickman` | Bỏ bộ phim người que (nặng khoảng 2 GB) |

Cài xong, mở lại Claude Code rồi nhắn thử:

> Làm giúp tôi một video TikTok 20 giây giới thiệu quán cà phê, có giọng đọc tiếng Việt.

## Có gì trong bộ này

| Skill | Dùng để |
|---|---|
| `lam-video` | Điều phối cả 6 bước, tự chọn công cụ phù hợp |
| `explainer-video` | Video giải thích, 132 mẫu có sẵn |
| `directing-stickman-videos` | Phim người que, bảng trắng |
| `seek2mp4` | Biến trang HTML động thành MP4 |
| `autocut-video` | Ghép ảnh và clip theo nhịp nhạc |
| `video-editing-skill` | Cắt im lặng, thêm phụ đề cho video quay sẵn |
| `youtube-kenh` | Đăng và quản lý video YouTube |
| `giong-noi` | Đọc chữ hoặc hát bằng giọng của chính bạn |
| `lam-nhac` | Tạo nhạc nền trên máy |

Ba phần cuối cần cài thêm, chỉ làm khi bạn cần:

- **YouTube:** [mcp_youtube/README.md](mcp_youtube/README.md)
- **Giọng nói:** [giong-noi/README.md](giong-noi/README.md)
- **Làm nhạc:** cài [ACE Music V1 Flash](https://github.com/ACE-Music/ACE-Music-V1-Flash#install)

## Trước khi dùng cho việc kinh doanh

- Mô hình nhái giọng OmniVoice **không cho dùng thương mại**. Video bán hàng nên dùng giọng Edge TTS hoặc tự thu.
- Chỉ nhái giọng của chính bạn, hoặc của người đã đồng ý.
- Nhạc có bản quyền: xin phép trước khi đăng.

Nguồn và giấy phép từng công cụ: [NGUON-VA-GIAY-PHEP.md](NGUON-VA-GIAY-PHEP.md).

## Gặp lỗi

| Hiện tượng | Cách xử lý |
|---|---|
| Vừa cài ffmpeg hay Node mà vẫn báo thiếu | Đóng PowerShell, mở lại rồi chạy lại bộ cài |
| Claude Code không thấy skill | Đóng hẳn Claude Code rồi mở lại |
| Video giải thích không có tiếng | Edge TTS cần mạng. Kiểm tra mạng rồi tạo lại giọng đọc |
| `seek2mp4` không chịu xuất | Chạy `node "$HOME\Videos\lam-video\_cong-cu\seek2mp4\dist\cli.js" setup` và làm theo hướng dẫn |

Chạy lại `cai-dat.ps1` bao nhiêu lần cũng được, phần đã có sẽ được bỏ qua.
