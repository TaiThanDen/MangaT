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

Trong các bản có trình kiểm tra phát hành MangaT, mục **Giới thiệu → Cập nhật phần mềm** kiểm tra bản phát hành ổn định mới nhất của fork MangaT trên GitHub. Thông báo chỉ xuất hiện khi bản phát hành có số phiên bản cao hơn bản đang chạy. Khi có bản mới, dùng **Mở trang phát hành** để xem hướng dẫn cài đặt. [Trang phát hành MangaT](https://github.com/TaiThanDen/manga-translator-ui/releases)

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

Kho embedding được mở ở chế độ chỉ đọc. Chọn file kho nghiên cứu bằng `MANGAT_RAG_DB`. `library.sqlite3` là thư viện riêng của mỗi người dùng. Kho nghiên cứu trên ổ MANGAT chứa OCR từ nguồn bên thứ ba và hiện chưa có bản tải công khai hay quy trình dựng lại trọn bộ. Nếu chưa có kho tương thích, bạn vẫn có thể nhập, đọc và dùng trình dịch đã cấu hình. [Phạm vi truy xuất](data/STORAGE.md#observed-research-vector-store) · [Phạm vi dữ liệu được đưa lên repo](data/STORAGE.md#public-repository-boundary)

### Kết nối Qwen qua Cloudflare Workers AI

Bước này dành cho checkout runtime có `manga_translator/mangat_rag.py`. Bản Linux đang được ghim ở mục 2 ra trước phần kết nối này. Để truy xuất theo lời thoại, cần cả tài khoản Workers AI riêng và một file SQLite tương thích với vector Qwen 512 chiều. Bản app và một token Workers AI có thể cài đặt độc lập với kho dữ liệu.

1. Đăng nhập **Cloudflare Dashboard**, vào **Workers AI**, rồi mở mục **REST API**.
2. Tạo token bằng mẫu Workers AI và chọn đúng tài khoản của bạn. Mẫu cấp quyền Workers AI **Read** và **Edit**. Sao chép **API Token** và **Account ID**. [Hướng dẫn REST API của Cloudflare](https://developers.cloudflare.com/workers-ai/get-started/rest-api/)
3. Mở thư mục runtime nơi bạn chạy app. Thêm các dòng sau vào tệp `.env` hiện có hoặc tạo tệp mới. Thay ba giá trị mẫu bằng thông tin của bạn. Giữ token trong tệp cục bộ.

   ```dotenv
   CLOUDFLARE_ACCOUNT_ID=your_account_id
   CLOUDFLARE_API_TOKEN=your_workers_ai_token
   MANGAT_RAG_DB="/absolute/path/to/canonical_rag_v2_vec.sqlite3"
   ```

4. Mở lại app, chọn trình dịch Gemini hoặc OpenAI mà bạn đã cấu hình. Trong Reader, chọn **Tiếng Việt**, bật **Dịch tự do** nếu công tắc đang tắt, rồi dịch một chương của bộ mới chưa có bản Việt tham chiếu hoặc bộ nhớ truyện phù hợp. Dòng `[MangaT RAG] Retrieved` trong log cho biết bước truy xuất đã chạy. Số ví dụ hữu ích có thể thay đổi theo nhóm trang.

MangaT chọn sẵn `@cf/qwen/qwen3-embedding-0.6b`. Qwen tạo vector từ một số câu OCR gửi lên Cloudflare, việc tìm ví dụ chạy trên SQLite cục bộ, và trình dịch Gemini hoặc OpenAI tạo bản dịch. Khi thiếu cấu hình, thiếu kho hoặc Workers AI trả lỗi, Reader tiếp tục dịch với thông tin sẵn có. [Model Qwen](https://developers.cloudflare.com/workers-ai/models/qwen3-embedding-0.6b/) · [Hạn mức Workers AI](https://developers.cloudflare.com/workers-ai/platform/pricing/)
