# Multiple Roblox (Multi-Instance & Anti-AFK)

![Platform](https://img.shields.io/badge/Platform-Windows%2010%2F11-0078D6?logo=windows&logoColor=white)
![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![Dependencies](https://img.shields.io/badge/Dependencies-Standard%20Library%20Only-brightgreen)
![License](https://img.shields.io/badge/License-MIT-blue)

Ứng dụng desktop nhẹ viết bằng Python giúp chạy **nhiều tài khoản Roblox cùng lúc** trên một máy tính Windows, tích hợp sẵn bộ **Anti-AFK xoay vòng đa cửa sổ** để treo máy dài hạn mà không bị ngắt kết nối sau 20 phút.

---

## Tính năng chính

- **Mở nhiều cửa sổ Roblox (Bảo vệ 2 lớp):**
  - Chiếm trước các đối tượng khóa hệ thống (`ROBLOX_singletonMutex`, `ROBLOX_singletonEvent`).
  - Tích hợp **Auto Handle Closer** sử dụng Windows Native API (`NtQuerySystemInformation` & `DuplicateHandle`) để tự động quét và đóng các singleton handle mới phát sinh trong tiến trình `RobloxPlayerBeta.exe`.
- **Anti-AFK đa cửa sổ thông minh:**
  - Tự động nhận diện toàn bộ cửa sổ Roblox đang chạy (hỗ trợ 2, 3 hoặc nhiều tài khoản cùng lúc).
  - Xử lý được cả cửa sổ đang thu nhỏ (*Minimize*): tự bung lên gửi tín hiệu rồi thu nhỏ lại như cũ.
  - Trả lại đúng vị trí con trỏ chuột và cửa sổ làm việc ban đầu ngay sau khi hoàn tất chu kỳ (~0.3 giây).
  - Hỗ trợ 3 chế độ thao tác: **Click chuột phải** (an toàn nhất), **Click chuột trái**, hoặc **Nhảy (phím Space)**.
- **Không cần cài thư viện ngoài:** Chỉ sử dụng thư viện chuẩn của Python (`tkinter`, `ctypes`, `threading`, `subprocess`).
- **Giao diện trực quan:** Theo dõi số cửa sổ đang chạy, nhật ký hoạt động (Log) theo thời gian thực, nút đóng nhanh toàn bộ Roblox và nút khởi động lại với quyền Administrator.

---

## Yêu cầu hệ thống

- Hệ điều hành: **Windows 10 / Windows 11** (hỗ trợ DPI Scaling).
- **Python 3.10 trở lên** (nếu chạy trực tiếp từ mã nguồn).

---

## Cài đặt & Chạy ứng dụng

### 1. Chạy trực tiếp bằng Python

```bash
git clone [https://github.com/minhtrim/multiple-roblox.git](https://github.com/minhtrim/multiple-roblox.git)
cd multiple-roblox
python multiple_roblox.py
```

### 2. Đóng gói thành file `.exe` độc lập (tùy chọn)

Cài đặt `pyinstaller` và đóng gói kèm cờ tự yêu cầu quyền Administrator:

```bash
pip install pyinstaller
pyinstaller --onefile --windowed --uac-admin --name "MultipleRoblox" multiple_roblox.py
```

File thực thi sau khi build sẽ nằm tại `dist/MultipleRoblox.exe`.

---

## Hướng dẫn sử dụng

1. **Đóng hoàn toàn Roblox:** Nhấn nút **Đóng hết Roblox** trên app (đảm bảo số cửa sổ đang chạy là `0`).
2. **Chạy với quyền Administrator:** Nếu thanh trạng thái báo quyền thường, nhấn **Khởi động lại với quyền Administrator**.
3. **Kích hoạt Multi-Roblox:** Nhấn **BẬT CHẾ ĐỘ MULTI-ROBLOX** và giữ app mở (có thể thu nhỏ xuống taskbar) trong suốt quá trình chơi.
4. **Mở nhiều tài khoản:**
   - Mở **Tài khoản 1** bằng trình duyệt chính (Chrome/Edge) và vào game.
   - Mở **Tài khoản 2** bằng cửa sổ **Ẩn danh (`Ctrl + Shift + N`)** hoặc trình duyệt khác rồi vào game.
5. **Bật Anti-AFK (khi cần treo máy):**
   - Chọn chu kỳ lặp (khuyên dùng **10–15 phút**) và kiểu thao tác (mặc định: **Click chuột phải**).
   - Nhấn **Test Anti-AFK ngay** để kiểm tra, sau đó nhấn **BẬT ANTI-AFK**.

---

## Khắc phục sự cố thường gặp

| Sự cố | Nguyên nhân | Cách khắc phục |
|---|---|---|
| Mở acc 2 khiến acc 1 bị đóng | Mở Roblox trước khi bật app hoặc thiếu quyền đóng Handle | Đóng hết Roblox, chạy app quyền **Administrator** rồi bật lại |
| Báo lỗi `Error 273` | Đăng nhập trùng 1 tài khoản ở cả 2 cửa sổ | Sử dụng 2 tài khoản Roblox khác nhau trên 2 phiên trình duyệt riêng biệt |
| Log báo `Access Denied` | Windows chặn quyền truy cập handle tiến trình | Bấm nút **Khởi động lại với quyền Administrator** |
| Treo máy lâu vẫn bị mất mạng | Máy tự động chuyển sang chế độ Sleep | Vào **Settings → Power & battery** đặt **Sleep (Plugged in)** thành **Never** |

---

## Lưu ý & Miễn trừ trách nhiệm

- Nên hạ **Graphics Quality** xuống mức thấp (1–2) ở tài khoản phụ để giảm tải RAM và GPU khi chạy nhiều cửa sổ.
- Công cụ chỉ tương tác với handle tiến trình và tín hiệu chuột/phím ở mức hệ điều hành, **không can thiệp bộ nhớ game, không inject DLL và không chỉnh sửa tệp thực thi của Roblox**.
- Dự án được phát triển cho mục đích học tập và sử dụng cá nhân. Người dùng tự chịu trách nhiệm khi sử dụng tuân theo Điều khoản dịch vụ của Roblox.

---

## License

Phát hành theo giấy phép [MIT](LICENSE).
