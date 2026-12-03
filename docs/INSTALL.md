# Cài và sử dụng MangaT trên Linux

[Giới thiệu](../README.vi.md) · [English quick start](../README.md) · [Mã nguồn app và extension](https://github.com/TaiThanDen/manga-translator-ui)

## 1. Chuẩn bị

Hướng dẫn dành cho máy Linux x86-64 có giao diện desktop. Chuẩn bị Git, Bash, [uv](https://docs.astral.sh/uv/getting-started/installation/), kết nối mạng và dung lượng trống cho môi trường Python cùng model tải về. Script chọn Python 3.12 qua uv. Google Chrome là tùy chọn nếu bạn muốn gửi trang sang app bằng extension.

Nếu chưa có Git và curl trên Ubuntu hoặc Debian, cài qua trình quản lý gói:

```bash
sudo apt install git curl
```

Có thể cài uv bằng trình cài chính thức rồi mở terminal mới để nhận PATH. [Hướng dẫn của Astral](https://docs.astral.sh/uv/getting-started/installation/)

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

Nếu Qt báo thiếu plugin `xcb`, kiểm tra thư viện Qt của bản phân phối. Trên Ubuntu/Debian, `libxcb-cursor0` và `libxkbcommon-x11-0` là hai gói cần kiểm tra trước. [Phụ thuộc Qt trên Linux](https://doc.qt.io/qt-6/linux-requirements.html)

## 2. Cài app từ terminal

```bash
git clone https://github.com/TaiThanDen/MangaT.git
cd MangaT
mangat_runtime="${XDG_DATA_HOME:-$HOME/.local/share}/mangat-runtime"
bash scripts/install_linux.sh "$mangat_runtime" cpu
cd "$mangat_runtime"
.venv/bin/python -m desktop_qt_ui.main
```

[Script cài](../scripts/install_linux.sh) tải đúng [commit runtime được ghim](https://github.com/TaiThanDen/manga-translator-ui/commit/9835162372a386d1a40756a958ac6aa58db2bcea) và cài các phụ thuộc theo `uv.lock` vào `.venv`. Có thể chạy lại cùng đường dẫn khi lần cài phụ thuộc bị ngắt. Nếu đường dẫn chứa checkout khác hoặc có sửa đổi trong file Git đang theo dõi, dùng một thư mục cài mới. Dùng đường dẫn đã chọn mỗi khi mở app.

Máy có NVIDIA và driver tương thích có thể chọn `cuda13.0` hoặc `cuda12.6` thay cho `cpu`. Chạy từ repo **MangaT**. Chọn backend CPU nếu không chắc driver hỗ trợ phiên bản nào.

```bash
bash scripts/install_linux.sh "$mangat_runtime" cuda13.0
```

Một số model phát hiện chữ, OCR và xóa chữ được tải riêng khi chọn hoặc chạy chức năng cần chúng. Lần dịch đầu tiên có thể cần thêm thời gian và kết nối tới nguồn model. Cài thư viện Python và mở app vẫn thực hiện được trước khi có khóa API hay dữ liệu embedding.

## 3. Kết nối extension Google Chrome

Từ thư mục runtime, đăng ký host cho tài khoản Linux hiện tại:

```bash
cd "${XDG_DATA_HOME:-$HOME/.local/share}/mangat-runtime"
.venv/bin/python desktop_qt_ui/mangat_native.py --register-chrome
```

Thay đường dẫn `cd` nếu bạn cài ở vị trí khác. Lệnh ghi cấu hình host `com.mangat.library` cho Google Chrome và trỏ nó tới checkout hiện tại. Nếu trước đó đã đăng ký host từ một checkout khác, lệnh này chuyển host sang checkout mới. Chạy lại lệnh nếu di chuyển runtime. Cần giữ thư mục runtime tại chỗ sau khi nạp extension. [Cách Chrome gọi native host](https://developer.chrome.com/docs/extensions/develop/concepts/native-messaging)

1. Mở `chrome://extensions` trong Google Chrome.
2. Bật **Developer mode**, chọn **Load unpacked**, rồi mở thư mục `mangat_extension/` bên trong runtime.
3. Mở một trang truyện hoặc chương trên MangaDex. Bấm chuột phải và chọn **Dịch trong MangaT** hoặc **Lưu làm bản tham khảo trong MangaT**.
4. Xem yêu cầu trong **Thư viện MangaT → Hàng đợi**. Nếu Chrome báo không thấy host, kiểm tra bạn đã đăng ký host cho đúng tài khoản Linux và đã nạp extension từ cùng checkout.

Đây là luồng cài thủ công trong Chrome. App cũng nhận link MangaDex trực tiếp nên có thể dùng khi chưa nạp extension. [Hướng dẫn Load unpacked của Chrome](https://developer.chrome.com/docs/extensions/get-started/tutorial/hello-world#load-unpacked)

## 4. Đọc và dịch chương đầu tiên

1. Mở **Thư viện MangaT**, dán đường dẫn MangaDex rồi bấm **Nhập link**. Với link truyện, dùng **Lấy danh sách chương**, chọn chương, rồi **Tải / Đọc**.
2. Để dịch, mở **API Management** trong app và cấu hình trình dịch bạn có quyền sử dụng. Chọn cùng trình dịch trong cấu hình tác vụ. Có thể dùng OpenAI hoặc Gemini nếu tài khoản, model và endpoint hỗ trợ tác vụ đã chọn. Một số thao tác đối chiếu và bộ nhớ trong prototype dùng Gemini.
3. Trong Reader, chọn ngôn ngữ đích và **Dịch chương**. Khi một trang có bản dịch, bạn có thể chuyển giữa ảnh nguồn và ảnh kết quả. Khi dùng API trực tuyến, nội dung cần xử lý có thể được gửi đến nhà cung cấp đã cấu hình.

Đọc ảnh nguồn đã tải không cần khóa dịch. Giữ khóa trong cài đặt local. [Cấu hình API của runtime](https://github.com/TaiThanDen/manga-translator-ui/blob/9835162372a386d1a40756a958ac6aa58db2bcea/doc/en/API_CONFIG.md) · [Luồng sử dụng prototype](product/USER_FLOWS.md#mangadex-companion-prototype)

## 5. Thư viện SQLite và DB embedding trên ổ MANGAT

| Dữ liệu | Cách dùng |
| --- | --- |
| **Thư viện app** | MangaT tự tạo `library.sqlite3` trong `${XDG_DATA_HOME:-$HOME/.local/share}/mangat` khi khởi động. Thư mục này lưu cùng assets, tiến độ đọc, ngữ cảnh và bản dịch đã lưu. |
| **Kho embedding nghiên cứu** | File `canonical_rag_v2_vec.sqlite3` nằm trên ổ MANGAT của dự án. App có thể đọc file tương thích để lấy ví dụ xưng hô và sắc thái tiếng Việt trong phạm vi thử nghiệm. |

Nếu đã có file embedding tương thích, gắn ổ dữ liệu rồi chạy từ thư mục runtime. Thay đường dẫn ví dụ bằng vị trí file thực tế.

```bash
MANGAT_RAG_DB="/path/to/MANGAT/canonical_rag_v2_vec.sqlite3" \
  .venv/bin/python -m desktop_qt_ui.main
```

Trên Linux, nếu ổ gắn tại `/run/media/<tài-khoản>/MANGAT` và file nằm ở thư mục gốc của ổ, prototype sẽ tự dò đường dẫn mặc định. Nếu dùng đường dẫn tùy chỉnh, hãy mở app từ lệnh trên trước khi gửi chương từ Chrome để phiên app đang chạy nhận biến môi trường.

Kho embedding được đọc bằng SQLite ở chế độ chỉ đọc. Giữ `MANGAT_RAG_DB` trỏ tới **file nghiên cứu**, tách khỏi `library.sqlite3` của app. Để Reader truy xuất theo lời thoại đang dịch, đặt thêm `CLOUDFLARE_ACCOUNT_ID` và `CLOUDFLARE_API_TOKEN` trong môi trường chạy app hoặc tệp `.env` riêng của runtime. Dùng token Workers AI của tài khoản bạn. App gửi một số câu OCR từ nhóm trang hiện tại đến Cloudflare để tạo vector, rồi tìm ví dụ trên SQLite cục bộ. Khi thiếu cấu hình hoặc truy xuất lỗi, Reader tiếp tục với gợi ý sẵn có và prompt dịch. File nghiên cứu có dữ liệu OCR bên thứ ba, hiện được lưu ngoài GitHub và chưa có gói tải công khai hoặc lệnh dựng lại trọn bộ. [Kiến trúc lưu trữ và phạm vi truy xuất](data/STORAGE.md#observed-research-vector-store)
