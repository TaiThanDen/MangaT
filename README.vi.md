<p align="center">
  <img src="docs/assets/mangat-logo.png" width="152" height="94" alt="">
</p>

<h1 align="center">MangaT</h1>

<p align="center">Đọc và dịch manga ngay trên máy tính, với thư viện lưu tại máy.</p>

<p align="center">
  <a href="https://github.com/TaiThanDen/MangaT/releases/download/v3.0.10/MangaT-Setup-x64.exe"><img src="https://img.shields.io/badge/Windows%20%20.EXE-2563EB?style=for-the-badge" alt="Tải MangaT cho Windows"></a>
  <a href="https://github.com/TaiThanDen/MangaT/releases/download/v3.0.10/mangat_amd64.deb"><img src="https://img.shields.io/badge/Ubuntu%20%20.DEB-B93812?style=for-the-badge&amp;logo=ubuntu&amp;logoColor=white" alt="Tải MangaT cho Ubuntu"></a>
  <a href="https://github.com/TaiThanDen/MangaT/releases/download/v3.0.10/MangaT-Chrome.zip"><img src="https://img.shields.io/badge/Chrome%20%20.ZIP-126554?style=for-the-badge&amp;logo=googlechrome&amp;logoColor=white" alt="Tải tiện ích MangaT cho Chrome"></a>
</p>

<p align="center">Desktop 3.0.10 · Chrome 0.2.6<br><a href="README.md">English</a> · <a href="#bắt-đầu">Bắt đầu</a> · <a href="https://github.com/TaiThanDen/MangaT/releases/tag/v3.0.10">Ghi chú phiên bản</a></p>

https://github.com/user-attachments/assets/4bca1b3e-af1a-4dba-8a13-a9f9794d099e

**Embedding tùy chọn.** Khi mở app lần đầu, chọn **Cài embedding** để tự tải và thiết lập truy xuất trên máy. Bạn cũng có thể cài thủ công. [Tải kho Qwen 512 chiều](https://github.com/TaiThanDen/MangaT/releases/download/v3.0.7/MangaT-Embedding-Qwen512.zip) · [Hướng dẫn cài đặt](docs/INSTALL.md#5-thư-viện-sqlite-và-kho-embedding).

## Bắt đầu

| Tải xuống | Bước đầu tiên |
| --- | --- |
| [Windows x64](https://github.com/TaiThanDen/MangaT/releases/download/v3.0.10/MangaT-Setup-x64.exe) | Trên Windows 11, mở bộ cài rồi tìm **MangaT** trong Start Menu. Bộ cài có tùy chọn tạo biểu tượng Desktop. |
| [Ubuntu amd64](https://github.com/TaiThanDen/MangaT/releases/download/v3.0.10/mangat_amd64.deb) | Trên Ubuntu 24.04 LTS, chạy `sudo apt install ./mangat_amd64.deb` từ thư mục đã tải, rồi mở **MangaT** từ danh sách ứng dụng. |
| [Tiện ích Chrome](https://github.com/TaiThanDen/MangaT/releases/download/v3.0.10/MangaT-Chrome.zip) | Giải nén ZIP, mở `chrome://extensions`, bật **Developer mode** rồi chọn **Load unpacked** và nạp thư mục `MangaT-Chrome`. |

Bộ cài Windows và Ubuntu tự đăng ký kết nối với Chrome. Bạn có thể nạp tiện ích trước rồi cài app sau. [Kiểm tra mã SHA-256](https://github.com/TaiThanDen/MangaT/releases/download/v3.0.10/SHA256SUMS.txt).

## Đọc chương đầu tiên

1. Dán link MangaDex vào MangaT hoặc chọn **Dịch chương này** trong tiện ích trên trang đọc được hỗ trợ. Tiện ích cũng có thể quét một dải chương và tìm ảnh bìa ở trang truyện.
2. Trong thư viện, dùng **Gộp truyện** để liên kết các mục cùng bộ từ nhiều nguồn. MangaT giữ các chương và bản dịch đã lưu.
3. Cấu hình trình dịch, chọn ngôn ngữ đích rồi bắt đầu đọc. MangaT nhận dạng chữ, dịch lời thoại và dàn chữ lên ảnh. Thư viện và tiến độ đọc lưu tại máy.

<details>
<summary>Cài từ mã nguồn trên Linux</summary>

Cài Git và [uv](https://docs.astral.sh/uv/getting-started/installation/), rồi chạy các lệnh sau:

```bash
git clone https://github.com/TaiThanDen/MangaT.git
cd MangaT
bash scripts/install_linux.sh
```

Xem [hướng dẫn cài đặt đầy đủ](docs/INSTALL.md) để biết phụ thuộc, cách chạy GPU và đăng ký kết nối Chrome khi cài từ mã nguồn.

</details>

[Mã nguồn desktop của bản phát hành](https://github.com/TaiThanDen/MangaT/tree/v3.0.6/runtime) · [Repo runtime](https://github.com/TaiThanDen/manga-translator-ui) · [Trạng thái và kết quả kiểm tra](docs/work/STATUS.md)

## Tài liệu và đóng góp

- [Tổng quan sản phẩm](docs/product/OVERVIEW.md) và [luồng sử dụng](docs/product/USER_FLOWS.md)
- [Kiến trúc](docs/architecture/OVERVIEW.md), [pipeline dịch](docs/architecture/TRANSLATION.md) và [dàn chữ](docs/architecture/TEXT_RENDERING.md)
- [Lưu trữ và truy xuất](docs/data/STORAGE.md), [đánh giá](docs/quality/EVALUATION.md) và [lộ trình](docs/work/ROADMAP.md)
- [Mục lục tài liệu](docs/README.md) và [hướng dẫn đóng góp](CONTRIBUTING.md)

Khi sửa tài liệu, chạy `python3 scripts/check_docs.py` và `git diff --check`.

## Giấy phép và dữ liệu

Repo tài liệu dùng [Apache-2.0](LICENSE) cho phần đóng góp gốc. Fork runtime dùng [GPL-3.0](https://github.com/TaiThanDen/manga-translator-ui/blob/main/LICENSE.txt). Model, font, từ điển và tập dữ liệu của bên thứ ba giữ điều khoản riêng. Thư viện cá nhân, khóa API, phiên trình duyệt, ảnh truyện và các bản dịch thu thập để nghiên cứu được lưu ngoài Git. [Nguồn dữ liệu và quyền sử dụng](docs/data/SOURCES.md)
