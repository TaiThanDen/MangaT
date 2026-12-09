# MangaT

**[Tải cho Windows](https://github.com/TaiThanDen/MangaT/releases/latest/download/MangaT-Setup-x64.exe)** · **[Tải cho Ubuntu](https://github.com/TaiThanDen/MangaT/releases/latest/download/mangat_amd64.deb)** · **[Tải tiện ích Chrome](https://github.com/TaiThanDen/MangaT/releases/download/chrome-v0.2.2/MangaT-Chrome.zip)**

[English](README.md) · [Hướng dẫn cài đặt](docs/INSTALL.md) · [Mã nguồn app và extension](runtime/) · [Trạng thái dự án](docs/work/STATUS.md)

MangaT là dự án mã nguồn mở giúp đọc manga bằng bản dịch AI có ngữ cảnh xuyên chương. Người đọc nhập truyện, chọn ngôn ngữ và đọc ngay trong app. MangaT xử lý OCR, dịch lời thoại và dàn chữ lên ảnh, đồng thời lưu thư viện, tiến độ đọc và ngữ cảnh truyện tại máy.

**Trạng thái · Prototype Qt có bộ cài CPU cho Windows và Ubuntu.**

Repo này có [app desktop](runtime/), [extension Chrome](runtime/mangat_extension/), [tài liệu](docs/README.md) và [dữ liệu mẫu cùng công cụ tạo kho embedding](runtime/embedding/README.md).

## Tính năng có thể thử

- Dán link truyện hoặc chương MangaDex vào thư viện, hoặc gửi từ extension Chrome.
- Đọc trang đơn, trang đôi hoặc cuộn liên tục, chuyển giữa trang nguồn và trang đã dịch, tiếp tục từ vị trí đọc đã lưu.
- Dịch chương bằng trình dịch do bạn cấu hình. Pipeline phát hiện vùng chữ, OCR, dịch, xóa chữ nguồn và dàn chữ lên ảnh.
- Ghép hai bản phát hành MangaDex để đối chiếu và thử bộ nhớ theo chương cho thuật ngữ, xưng hô. Một số thao tác xem trước và cập nhật ngữ cảnh dùng Gemini.
- App tạo thư viện SQLite riêng khi dùng lần đầu. Kho embedding SQLite cục bộ là tùy chọn và được mở ở chế độ chỉ đọc.

Tiện ích Chrome được phát hành dưới dạng ZIP để nạp bằng Load unpacked. Novel/EPUB và gói kiến thức dùng chung vẫn đang mở. Xem kết quả thử và giới hạn trong [trạng thái dự án](docs/work/STATUS.md).

## Cài từ bản phát hành

- **Windows 11 x64** · mở `MangaT-Setup-x64.exe`. MangaT xuất hiện trong Start Menu và có tùy chọn tạo shortcut trên Desktop.
- **Ubuntu Desktop x64** · chạy `sudo apt install ./mangat_amd64.deb` từ thư mục tải. Mở **MangaT** trong danh sách ứng dụng.
- **Chrome** · cài app desktop trước để đăng ký kết nối. Giải nén `MangaT-Chrome.zip`, mở `chrome://extensions`, bật **Developer mode** rồi chọn **Load unpacked** và chọn thư mục `MangaT-Chrome`.

## Cài từ mã nguồn trên Linux

Cài Git và [uv](https://docs.astral.sh/uv/getting-started/installation/), rồi chạy các lệnh dưới đây. Mặc định script dùng CPU.

```bash
git clone https://github.com/TaiThanDen/MangaT.git
cd MangaT
bash scripts/install_linux.sh
cd runtime
.venv/bin/python -m desktop_qt_ui.main
```

Cài extension bằng cách đăng ký native host từ thư mục runtime với lệnh `.venv/bin/python desktop_qt_ui/mangat_native.py --register-chrome`. Trong `chrome://extensions`, bật **Developer mode**, chọn **Load unpacked** và mở thư mục `mangat_extension/` trong runtime.

[Hướng dẫn Linux](docs/INSTALL.md) có cách chạy GPU, nhập chương đầu tiên, cấu hình dịch và tạo kho SQLite mẫu tại máy bằng Qwen. Trọng số model được tải riêng.

## Tài liệu và đóng góp

- [Tổng quan sản phẩm](docs/product/OVERVIEW.md) và [luồng sử dụng](docs/product/USER_FLOWS.md)
- [Kiến trúc](docs/architecture/OVERVIEW.md), [pipeline dịch](docs/architecture/TRANSLATION.md) và [dàn chữ](docs/architecture/TEXT_RENDERING.md)
- [Lưu trữ và truy xuất](docs/data/STORAGE.md), [đánh giá](docs/quality/EVALUATION.md) và [lộ trình](docs/work/ROADMAP.md)
- [Mục lục tài liệu](docs/README.md) và [hướng dẫn đóng góp](CONTRIBUTING.md)

Khi sửa tài liệu, chạy `python3 scripts/check_docs.py` và `git diff --check`.

## Giấy phép và dữ liệu

Repo tài liệu dùng [Apache-2.0](LICENSE) cho phần đóng góp gốc. Mã runtime dùng [GPL-3.0](runtime/LICENSE.txt). Model, font, từ điển và tập dữ liệu của bên thứ ba giữ điều khoản riêng. Thư viện cá nhân, khóa API, phiên trình duyệt, ảnh truyện và các bản dịch thu thập để nghiên cứu được lưu ngoài Git. [Nguồn dữ liệu và quyền sử dụng](docs/data/SOURCES.md)
