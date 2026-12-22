---
name: lam-nhac
description: Tạo nhạc có lời hoặc không lời ngay trên máy bằng ACE Music V1 Flash để làm nhạc nền video. Dùng khi người dùng nói "làm nhạc", "tạo nhạc nền", "viết bài hát", "làm bài hát cho video". Cần cài ACE Music trước.
---

# Làm nhạc bằng ACE Music

Kiểm bằng `Get-Command acemusic`. Chưa có thì chỉ người dùng cài theo
https://github.com/ACE-Music/ACE-Music-V1-Flash#install (cần khoảng 13 GB ổ đĩa, card từ 8 GB bộ nhớ).

```powershell
acemusic service start
acemusic run "Warm acoustic pop, 95 BPM, soft guitar, female vocal" --lyrics-file loi.txt --seed 11 -o bai-1.mp3
acemusic run "Warm acoustic pop, 95 BPM, soft guitar, female vocal" --lyrics-file loi.txt --seed 22 -o bai-2.mp3
acemusic service stop
```

- Mô tả phong cách viết bằng tiếng Anh, lời hát tiếng Việt được.
- Làm 2 bản khác `--seed` để người dùng chọn. Bỏ `--lyrics-file` nếu không cần lời, thêm `--duration` để đặt số giây.
- Lời hát phải đọc lại và sửa vần trước khi làm nhạc.
- Card đồ họa đang chạy mô hình AI khác thì tắt bớt, nếu không sẽ thiếu bộ nhớ. Hỏi người dùng trước khi tắt.
- Dùng cho kinh doanh thì đọc giấy phép của mô hình trên trang gốc trước.
