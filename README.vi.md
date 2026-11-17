# MangaT

[English](README.md) · [Tài liệu](docs/README.md) · [Trạng thái](docs/work/STATUS.md)

Repository: [TaiThanDen/MangaT](https://github.com/TaiThanDen/MangaT)

MangaT là dự án desktop mã nguồn mở giúp đọc Manga và Novel bằng bản dịch AI có ngữ cảnh xuyên chương. Người đọc phổ thông là nhóm chính; chế độ biên tập mở các công cụ chỉnh sâu trên cùng dự án.

**Hiện chỉ có tài liệu và nghiên cứu. Chưa có app chạy được, bộ cài, connector được triển khai hoặc kết quả benchmark.**

## Hướng sản phẩm

- Dán link nguồn được hỗ trợ hoặc nhập file, chọn ngôn ngữ, bấm dịch rồi đọc.
- Một workspace có browser nguồn, Reader do app quản lý và sidebar công cụ thu gọn được.
- App tự xử lý; không dừng luồng đọc để hỏi kiến thức thuật ngữ, người nói hay dàn chữ.
- Giữ thuật ngữ, xưng hô, giọng nhân vật và sự kiện bằng bộ nhớ có cấu trúc, có nguồn.
- Dàn chữ tự động cho hội thoại thông thường; giữ nhấn mạnh và dùng hiển thị dự phòng khi xử lý hình phức tạp chưa tốt.
- Dữ liệu dự án lưu tại máy. Gói kiến thức cộng đồng và đồng bộ là các phần mở rộng sau.

App phân biệt ngôn ngữ nguyên tác với ngôn ngữ của bản đang đọc. Dịch qua bản trung gian vẫn được hỗ trợ nhưng không được ghi thành dịch trực tiếp từ nguyên tác.

## Công nghệ đang đề xuất

Electron + TypeScript + React; Python worker; SQLite và file store local. Qdrant local và embedding đa ngôn ngữ là các ứng viên thí nghiệm RAG. SDK model được bọc bằng interface của app.

Chưa khóa model, upstream hoặc thư viện trước prototype. Chưa fork browser/app dịch nào. MangaDex là connector nội dung đầu tiên được đề xuất; API công khai đã xác định tồn tại, còn endpoint và điều kiện tích hợp cần kiểm tra khi triển khai.

## Đọc tài liệu

Bắt đầu từ [router](docs/README.md), [tổng quan](docs/product/OVERVIEW.md), [yêu cầu](docs/product/REQUIREMENTS.md), [quyết định](docs/decisions/DECISIONS.md) và [lộ trình](docs/work/ROADMAP.md).

Tài liệu kỹ thuật chủ yếu viết bằng tiếng Việt; đây là lựa chọn của đợt tổng hợp hiện tại, không phải quyết định khóa ngôn ngữ giao diện sản phẩm.

## Đóng góp và kiểm tra

Đọc [hướng dẫn đóng góp](CONTRIBUTING.md). Kiểm tra tài liệu bằng:

```sh
python3 scripts/check_docs.py
```

Chưa có lệnh cài/chạy ứng dụng. Chưa phân phối truyện, model weights hoặc kho bản dịch trong repo.

Phần đóng góp gốc dùng [Apache-2.0](LICENSE). Dữ liệu, font, từ điển, model và mã nguồn bên ngoài giữ điều khoản riêng; xem [nguồn dữ liệu](docs/data/SOURCES.md).
