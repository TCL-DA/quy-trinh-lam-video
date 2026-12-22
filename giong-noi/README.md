# Đọc và hát bằng giọng của bạn

Chạy hoàn toàn trên máy, bản thu không gửi đi đâu. Chỉ dùng giọng của chính bạn hoặc của người đã đồng ý.

> Mô hình OmniVoice theo giấy phép CC-BY-NC: **không dùng cho video kinh doanh**.

## Cài đặt

Cần card NVIDIA còn trống khoảng 4 GB bộ nhớ, [Python 3.11](https://www.python.org/downloads/) và khoảng 15 GB ổ đĩa.

```powershell
cd giong-noi
powershell -ExecutionPolicy Bypass -File .\cai-giong.ps1          # phần đọc chữ
powershell -ExecutionPolicy Bypass -File .\cai-giong.ps1 -CaHat   # thêm phần hát
```

## Đọc chữ

1. Chạy `.\mo-giong.ps1`, trình duyệt mở trang thu giọng.
2. Bấm thu, đọc câu mẫu, bấm **Lưu làm mẫu giọng**.
3. Gõ nội dung, bấm **Tạo giọng đọc**.

Có mẫu rồi thì đọc thẳng bằng lệnh, không cần mở trang:

```powershell
.\doc.ps1 -Chu "Xin chào anh chị." -Ten chao
```

Số, kg, %, °C và tiền đồng được tự đổi thành chữ. File ra ở `Videos\lam-video\giong\ra`.

## Muốn giọng giống hơn

Thu 1 đến 2 phút nói tự nhiên trong phòng yên, rồi để máy thử từng đoạn và chọn đoạn tốt nhất:

```powershell
.\venv\Scripts\python.exe chon_mau.py chep "ban-thu.m4a" "tam"
# Mở tam\cau.json, sửa những chữ máy nghe sai. Câu không chắc thì để "loi": ""
.\venv\Scripts\python.exe chon_mau.py chon "tam"
```

Chép `tam\thu\mauNN.wav` được chọn vào `Videos\lam-video\giong\mau`, đặt tên `mau_<YYMMDD>_<HHMMSS>.wav`,
kèm file `.txt` cùng tên ghi đúng lời. Mẫu có tên mới nhất là mẫu được dùng.

## Hát một bài

Cần bản nhạc **có người hát**. Máy tách lời, đổi sang giọng bạn rồi ghép lại với nhạc nền.

```powershell
.\hat.ps1 -BaiNhac "D:\Nhac\bai.mp3" -Ten bai-hat
.\hat.ps1 -BaiNhac "D:\Nhac\bai.mp3" -Ten thu-doan -Tu 60 -Dai 30   # làm thử 30 giây
```

Ca sĩ nữ hoặc giọng quá cao thì thêm `-Nang -12`. Nhạc có bản quyền chỉ nên nghe riêng.
