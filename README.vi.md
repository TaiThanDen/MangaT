# MangaT

[English](README.md) · [Hướng dẫn cài đặt](docs/INSTALL.md) · [Mã nguồn app và extension](https://github.com/TaiThanDen/manga-translator-ui) · [Trạng thái dự án](docs/work/STATUS.md)

MangaT là dự án mã nguồn mở giúp đọc manga bằng bản dịch AI có ngữ cảnh xuyên chương. Người đọc nhập truyện, chọn ngôn ngữ và đọc ngay trong app. MangaT xử lý OCR, dịch lời thoại và dàn chữ lên ảnh, đồng thời lưu thư viện, tiến độ đọc và ngữ cảnh truyện tại máy.

**Trạng thái · Prototype Qt cài từ mã nguồn.** Dự án có hai repo GitHub.

| Repo | Nội dung |
| --- | --- |
| [TaiThanDen/MangaT](https://github.com/TaiThanDen/MangaT) | Tài liệu, script cài từ dòng lệnh trên Linux, công cụ và catalog nghiên cứu. |
| [TaiThanDen/manga-translator-ui](https://github.com/TaiThanDen/manga-translator-ui) | App desktop Python/Qt, pipeline dịch, [extension Chrome](https://github.com/TaiThanDen/manga-translator-ui/tree/main/mangat_extension) và tiến trình kết nối Chrome với app. |

## Tính năng có thể thử

- Dán link truyện hoặc chương MangaDex vào thư viện, hoặc gửi từ extension Chrome.
- Đọc trang đơn, trang đôi hoặc cuộn liên tục, chuyển giữa trang nguồn và trang đã dịch, tiếp tục từ vị trí đọc đã lưu.
- Dịch chương bằng trình dịch do bạn cấu hình. Pipeline phát hiện vùng chữ, OCR, dịch, xóa chữ nguồn và dàn chữ lên ảnh.
- Ghép hai bản phát hành MangaDex để đối chiếu và thử bộ nhớ theo chương cho thuật ngữ, xưng hô. Một số thao tác xem trước và cập nhật ngữ cảnh dùng Gemini.
- App tạo thư viện SQLite riêng khi dùng lần đầu. Kho embedding Qwen dùng cho nghiên cứu là tùy chọn và được đọc ở chế độ chỉ đọc.

Hướng dẫn hiện dành cho Linux x86-64. Bộ cài phát hành của MangaT, gói Chrome Web Store, Novel/EPUB và gói kiến thức dùng chung vẫn đang mở. Xem kết quả thử và giới hạn trong [trạng thái dự án](docs/work/STATUS.md).

## Cài và chạy

Cài Git và [uv](https://docs.astral.sh/uv/getting-started/installation/), rồi chạy các lệnh dưới đây. Mặc định script dùng CPU.

```bash
git clone https://github.com/TaiThanDen/MangaT.git
cd MangaT
mangat_runtime="${XDG_DATA_HOME:-$HOME/.local/share}/mangat-runtime"
bash scripts/install_linux.sh "$mangat_runtime"
cd "$mangat_runtime"
.venv/bin/python -m desktop_qt_ui.main
```

Cài extension bằng cách đăng ký native host từ thư mục runtime với lệnh `.venv/bin/python desktop_qt_ui/mangat_native.py --register-chrome`. Trong `chrome://extensions`, bật **Developer mode**, chọn **Load unpacked** và mở thư mục `mangat_extension/` trong runtime.

[Hướng dẫn cài đặt đầy đủ](docs/INSTALL.md) có phần phụ thuộc hệ thống, chạy GPU, nhập chương đầu tiên, cấu hình dịch và dùng file embedding tương thích đã có. GitHub có mã app và extension. Model tải riêng, còn file embedding trên ổ MANGAT là dữ liệu local và hiện chưa có gói tải công khai.

## Tài liệu và đóng góp

- [Tổng quan sản phẩm](docs/product/OVERVIEW.md) và [luồng sử dụng](docs/product/USER_FLOWS.md)
- [Kiến trúc](docs/architecture/OVERVIEW.md), [pipeline dịch](docs/architecture/TRANSLATION.md) và [dàn chữ](docs/architecture/TEXT_RENDERING.md)
- [Lưu trữ và truy xuất](docs/data/STORAGE.md), [đánh giá](docs/quality/EVALUATION.md) và [lộ trình](docs/work/ROADMAP.md)
- [Mục lục tài liệu](docs/README.md) và [hướng dẫn đóng góp](CONTRIBUTING.md)

Khi sửa tài liệu, chạy `python3 scripts/check_docs.py` và `git diff --check`.

## Giấy phép và dữ liệu

Repo tài liệu dùng [Apache-2.0](LICENSE) cho phần đóng góp gốc. Fork runtime dùng [GPL-3.0](https://github.com/TaiThanDen/manga-translator-ui/blob/main/LICENSE.txt). Model, font, từ điển và tập dữ liệu của bên thứ ba giữ điều khoản riêng. Thư viện cá nhân, khóa API, phiên trình duyệt, ảnh truyện và các bản dịch thu thập để nghiên cứu được lưu ngoài Git. [Nguồn dữ liệu và quyền sử dụng](docs/data/SOURCES.md)
