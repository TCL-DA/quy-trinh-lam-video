---
name: giong-noi
description: Đọc chữ hoặc hát lại một bài bằng giọng của chính người dùng, chạy trên máy (OmniVoice và Seed-VC). Dùng khi người dùng nói "đọc bằng giọng tôi", "nhái giọng tôi", "lồng tiếng bằng giọng tôi", "hát bài này bằng giọng tôi", "thu giọng mẫu". Cần card NVIDIA và phải cài thêm trước.
---

# Giọng nói của người dùng

Chỉ nhái giọng của chính người dùng, hoặc của người đã đồng ý. Không làm bản giả giọng để lừa người nghe.
Mô hình OmniVoice cấm dùng thương mại: video kinh doanh thì dùng Edge TTS hoặc thu thật.

Script nằm trong `$env:VIDEO_BO_CONG_CU\giong-noi`. Chưa có thư mục `venv` ở đó nghĩa là chưa cài,
hướng dẫn người dùng theo `README.md` cùng thư mục. Bản thu và kết quả để ở `<kho>\giong`.

```powershell
cd "$env:VIDEO_BO_CONG_CU\giong-noi"
.\mo-giong.ps1                                         # mở trang thu mẫu và đọc chữ
.\doc.ps1 -Chu "Xin chào anh chị." -Ten chao           # đọc chữ ra MP3
.\hat.ps1 -BaiNhac "D:\Nhac\bai.mp3" -Ten bai-hat      # hát lại bài, cần bản có người hát
```

- Mẫu giọng tốt: 5 đến 11 giây, phòng yên, nói tự nhiên, lời ghi đúng từng chữ.
- Có bản thu dài 1 đến 2 phút thì dùng `chon_mau.py` để chọn đoạn cho ra giọng giống nhất.
- Hát: giọng ca sĩ nữ hoặc quá cao thì thử `-Nang -12`. Chỉ dùng 0 hoặc ±12 vì nhạc nền không đổi tông theo.
- Nhạc có bản quyền chỉ để nghe riêng.
- AI không nghe được, nên để người dùng nghe và quyết định bản nào giống.
