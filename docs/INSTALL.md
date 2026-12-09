# Cài và sử dụng MangaT

[Giới thiệu](../README.vi.md) · [English quick start](../README.md) · [Mã nguồn app và extension](../runtime/)

## Cài từ GitHub Releases

Tải bộ cài CPU và tiện ích tương ứng từ [trang phát hành](https://github.com/TaiThanDen/MangaT/releases/latest).

- **Windows 11 x64** · mở `MangaT-Setup-x64.exe`. Cài xong tìm **MangaT** trong Start Menu hoặc mở shortcut trên Desktop nếu đã chọn tạo.
- **Ubuntu Desktop x86-64** · mở terminal trong thư mục chứa gói vừa tải và chạy `sudo apt install ./mangat_amd64.deb`. Tìm **MangaT** trong danh sách ứng dụng. Bộ cài được kiểm tra trên Ubuntu 24.04.

Để gửi chương từ Chrome, cài bộ desktop trước. Giải nén `MangaT-Chrome.zip`, vào `chrome://extensions`, bật **Developer mode**, chọn **Load unpacked** rồi chọn thư mục `MangaT-Chrome` vừa giải nén. Giữ thư mục đó ở nguyên vị trí. Bộ cài desktop đăng ký native host cho Google Chrome. [Hướng dẫn nạp tiện ích của Chrome](https://developer.chrome.com/docs/extensions/get-started/tutorial/hello-world#load-unpacked)

Trên Comix, mở chương ở chế độ cuộn dọc rồi chọn **Dịch chương này** trong tiện ích hoặc **Dịch chương này trong MangaT** từ menu chuột phải. Trên trang bộ truyện, dùng **Tải nhiều chương** và cấp quyền đọc trang khi Chrome hỏi. Sau khi lượt tải được xác nhận, có thể đóng popup. Giữ tab chương đang đọc mở nếu gửi trực tiếp từ tab đó. Các chương nhập từ cùng ID truyện Comix được xếp chung một bộ. Khi nhập lại từ bộ đã bị tách, app chuyển các chương cũ về cùng bộ và giữ ID chương, trang đã lưu và bản dịch.

Nếu Chrome trên Ubuntu vẫn trỏ đến bản cài từ mã nguồn cũ, chạy `.venv/bin/python desktop_qt_ui/mangat_native.py --unregister-chrome` từ checkout runtime cũ rồi mở lại Chrome để dùng cấu hình do gói `.deb` cài.

## Cài từ mã nguồn trên Linux

### 1. Chuẩn bị

Hướng dẫn dành cho máy Linux x86-64 có giao diện desktop. Chuẩn bị Git, Bash, [uv](https://docs.astral.sh/uv/getting-started/installation/), kết nối mạng và dung lượng trống cho môi trường Python cùng model tải về. Script chọn Python 3.12 qua uv. Google Chrome là tùy chọn nếu bạn muốn gửi trang sang app bằng extension.

Nếu chưa có Git và curl trên Ubuntu hoặc Debian, cài qua trình quản lý gói:

```bash
sudo apt install git curl fonts-dejavu-core fonts-noto-cjk
```

Có thể cài uv bằng trình cài chính thức rồi mở terminal mới để nhận PATH. [Hướng dẫn của Astral](https://docs.astral.sh/uv/getting-started/installation/)

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

Nếu Qt báo thiếu plugin `xcb`, kiểm tra thư viện Qt của bản phân phối. Trên Ubuntu/Debian, `libxcb-cursor0` và `libxkbcommon-x11-0` là hai gói cần kiểm tra trước. [Phụ thuộc Qt trên Linux](https://doc.qt.io/qt-6/linux-requirements.html)

### 2. Cài app từ terminal

```bash
git clone https://github.com/TaiThanDen/MangaT.git
cd MangaT
bash scripts/install_linux.sh cpu
cd runtime
.venv/bin/python -m desktop_qt_ui.main
```

[Script cài](../scripts/install_linux.sh) dùng thư mục `runtime/` trong checkout MangaT và cài phụ thuộc theo `runtime/uv.lock` vào `runtime/.venv`. Nếu lần cài bị ngắt, chạy lại cùng lệnh.

Máy có NVIDIA và driver tương thích có thể chọn `cuda13.0` hoặc `cuda12.6` thay cho `cpu`. Chạy từ repo **MangaT**. Chọn backend CPU nếu không chắc driver hỗ trợ phiên bản nào.

```bash
bash scripts/install_linux.sh cuda13.0
```

Một số model phát hiện chữ, OCR và xóa chữ được tải riêng khi chọn hoặc chạy chức năng cần chúng. Lần dịch đầu tiên có thể cần thêm thời gian và kết nối tới nguồn model. Cài thư viện Python và mở app vẫn thực hiện được trước khi có khóa API hay dữ liệu embedding.

Trong các bản có trình kiểm tra phát hành MangaT, mục **Giới thiệu → Cập nhật phần mềm** kiểm tra bản phát hành ổn định mới nhất của repo MangaT trên GitHub. Thông báo chỉ xuất hiện khi bản phát hành có số phiên bản cao hơn bản đang chạy. Khi có bản mới, dùng **Mở trang phát hành** để xem hướng dẫn cài đặt. [Trang phát hành MangaT](https://github.com/TaiThanDen/MangaT/releases)

### 3. Kết nối extension Google Chrome

Từ thư mục runtime, đăng ký host cho tài khoản Linux hiện tại:

```bash
# Từ thư mục gốc của MangaT
cd runtime
.venv/bin/python desktop_qt_ui/mangat_native.py --register-chrome
```

Thay đường dẫn `cd` nếu bạn cài ở vị trí khác. Lệnh ghi cấu hình host `com.mangat.library` cho Google Chrome và trỏ nó tới checkout hiện tại. Nếu trước đó đã đăng ký host từ một checkout khác, lệnh này chuyển host sang checkout mới. Chạy lại lệnh nếu di chuyển runtime. Cần giữ thư mục runtime tại chỗ sau khi nạp extension. [Cách Chrome gọi native host](https://developer.chrome.com/docs/extensions/develop/concepts/native-messaging)

1. Mở `chrome://extensions` trong Google Chrome.
2. Bật **Developer mode**, chọn **Load unpacked**, rồi mở thư mục `mangat_extension/` bên trong runtime.
3. Mở một trang truyện hoặc chương trên MangaDex. Bấm chuột phải và chọn **Dịch trong MangaT** hoặc **Lưu làm bản tham khảo trong MangaT**.
4. Xem yêu cầu trong **Thư viện MangaT → Hàng đợi**. Nếu Chrome báo không thấy host, kiểm tra bạn đã đăng ký host cho đúng tài khoản Linux và đã nạp extension từ cùng checkout.

Đây là luồng cài thủ công trong Chrome. App cũng nhận link MangaDex trực tiếp nên có thể dùng khi chưa nạp extension. [Hướng dẫn Load unpacked của Chrome](https://developer.chrome.com/docs/extensions/get-started/tutorial/hello-world#load-unpacked)

### 4. Đọc và dịch chương đầu tiên

1. Mở **Thư viện MangaT**, dán đường dẫn MangaDex rồi bấm **Nhập link**. Với link truyện, dùng **Lấy danh sách chương**, chọn chương, rồi **Tải / Đọc**.
2. Để dịch, mở **API Management** trong app và cấu hình trình dịch bạn có quyền sử dụng. Chọn cùng trình dịch trong cấu hình tác vụ. Có thể dùng OpenAI hoặc Gemini nếu tài khoản, model và endpoint hỗ trợ tác vụ đã chọn. Một số thao tác đối chiếu và bộ nhớ trong prototype dùng Gemini.
3. Trong Reader, chọn ngôn ngữ đích và **Dịch chương**. Khi một trang có bản dịch, bạn có thể chuyển giữa ảnh nguồn và ảnh kết quả. Khi dùng API trực tuyến, nội dung cần xử lý có thể được gửi đến nhà cung cấp đã cấu hình.

Đọc ảnh nguồn đã tải không cần khóa dịch. Giữ khóa trong cài đặt local. [Cấu hình API của runtime](../runtime/doc/en/API_CONFIG.md) · [Luồng sử dụng prototype](product/USER_FLOWS.md#mangadex-companion-prototype)

### 5. Thư viện SQLite và kho embedding

Repo có sẵn [dữ liệu tiếng Việt và công cụ tạo kho SQLite mẫu](../runtime/embedding/README.md). Chọn nhà cung cấp Qwen bên dưới rồi tạo kho tại máy. Kho mẫu gồm 12 câu thoại gốc để thử truy xuất theo giọng thoại.

| Dữ liệu | Cách dùng |
| --- | --- |
| **Thư viện app** | MangaT tự tạo `library.sqlite3` trong `${XDG_DATA_HOME:-$HOME/.local/share}/mangat` khi khởi động. Thư mục này lưu cùng assets, tiến độ đọc, ngữ cảnh và bản dịch đã lưu. |
| **Kho embedding tùy chọn** | Dùng tệp SQLite tương thích do bạn tạo. App mở kho này ở chế độ chỉ đọc. |

Sau khi tạo kho, đặt `MANGAT_RAG_DB` thành đường dẫn tệp SQLite rồi khởi động app từ thư mục runtime. Nếu thiếu kho embedding, bạn vẫn có thể nhập chương, đọc và dịch bằng trình dịch đã cấu hình. [Hướng dẫn lưu trữ](data/STORAGE.md#optional-sqlite-embedding-index)

### Kết nối Qwen qua Cloudflare Workers AI

Để truy xuất theo lời thoại với bản Linux ở mục 2, cần tài khoản Workers AI riêng và một file SQLite tương thích với vector Qwen 512 chiều. Bản app và một token Workers AI có thể cài đặt độc lập với kho dữ liệu.

1. Đăng nhập **Cloudflare Dashboard**, vào **Workers AI**, rồi mở mục **REST API**.
2. Tạo token bằng mẫu Workers AI và chọn đúng tài khoản của bạn. Mẫu cấp quyền Workers AI **Read** và **Edit**. Sao chép **API Token** và **Account ID**. [Hướng dẫn REST API của Cloudflare](https://developers.cloudflare.com/workers-ai/get-started/rest-api/)
3. Trong checkout có tab **Kết nối API → Embedding**, chọn **Cloudflare Workers AI**, nhập **Account ID** và **API Key**, rồi bấm **Kiểm tra kết nối embedding** và **Lưu**. Kết nối Embedding dùng chung khi đổi cấu hình API dịch. App lưu riêng URL và khóa của mỗi nhà cung cấp trong `.env`.

   Với bản chạy chưa có tab Embedding, điền các giá trị sau vào tệp `.env` trong runtime rồi mở lại app:

   ```dotenv
   CLOUDFLARE_ACCOUNT_ID=your_account_id
   CLOUDFLARE_API_TOKEN=your_workers_ai_token
   MANGAT_RAG_DB="/absolute/path/to/canonical_rag_v2_vec.sqlite3"
   ```

4. Chọn trình dịch Gemini hoặc OpenAI mà bạn đã cấu hình. Trong Reader, chọn **Tiếng Việt**, bật **Dịch tự do** nếu công tắc đang tắt, rồi bấm dịch một chương của bộ mới chưa có bản Việt tham chiếu hoặc bộ nhớ truyện phù hợp. Dòng `[MangaT RAG] Retrieved` trong log cho biết bước truy xuất đã chạy. Số ví dụ hữu ích có thể thay đổi theo nhóm trang.

MangaT chọn sẵn `@cf/qwen/qwen3-embedding-0.6b`. Qwen tạo vector từ một số câu OCR gửi lên Cloudflare, việc tìm ví dụ chạy trên SQLite cục bộ, và trình dịch Gemini hoặc OpenAI tạo bản dịch. Khi thiếu cấu hình, thiếu kho hoặc Workers AI trả lỗi, Reader tiếp tục dịch với thông tin sẵn có. [Model Qwen](https://developers.cloudflare.com/workers-ai/models/qwen3-embedding-0.6b/) · [Hạn mức Workers AI](https://developers.cloudflare.com/workers-ai/platform/pricing/)

#### Nhà cung cấp Embedding khác

Các lựa chọn dùng `Qwen3-Embedding-0.6B`, cùng model với kho vector 512 chiều hiện tại. App lấy 512 chiều đầu rồi chuẩn hóa. Nếu đổi sang model khác, cần kho tương ứng. Kiểm tra kết nối xác nhận máy chủ trả vector dùng được về mặt định dạng. Độ tương đồng giữa các bản triển khai hoặc bản lượng tử hóa vẫn cần đo riêng.

| Nhà cung cấp | URL gốc mặc định | Model hoặc cấu hình máy chủ |
| --- | --- | --- |
| SiliconFlow | `https://api.siliconflow.com/v1` | Dùng API key SiliconFlow và `Qwen/Qwen3-Embedding-0.6B`. [API Embeddings](https://docs.siliconflow.com/en/api-reference/embeddings/create-embeddings) |
| Ollama | `http://127.0.0.1:11434/v1` | Nạp tag `qwen3-embedding:0.6b-fp16`. [Phiên bản model](https://registry.ollama.com/library/qwen3-embedding/tags) · [API tương thích OpenAI](https://docs.ollama.com/api/openai-compatibility) |
| LM Studio | `http://127.0.0.1:1234/v1` | Nạp bản GGUF Qwen 0.6B với mã `Qwen/Qwen3-Embedding-0.6B` bằng tùy chọn `lms load --identifier`. [Model GGUF](https://huggingface.co/Qwen/Qwen3-Embedding-0.6B-GGUF) · [Đặt mã model](https://lmstudio.ai/docs/cli/local-models/load) |
| vLLM | `http://127.0.0.1:8000/v1` | Chạy `Qwen/Qwen3-Embedding-0.6B` với runner `pooling`. [Hướng dẫn vLLM](https://docs.vllm.ai/en/stable/models/pooling_models/embed/) |
| Hugging Face TEI | `http://127.0.0.1:8080/v1` | Khởi động TEI với `--model-id Qwen/Qwen3-Embedding-0.6B`. MangaT gửi mã API `text-embeddings-inference` theo giao thức TEI. [Hướng dẫn TEI](https://huggingface.co/docs/text-embeddings-inference/en/quick_tour) |
| Embedding tương thích OpenAI | Nhập URL của máy chủ | Phục vụ `Qwen/Qwen3-Embedding-0.6B` qua `/embeddings`. |

Bạn có thể bỏ trống API key cho máy chủ ở địa chỉ loopback nếu máy chủ không yêu cầu xác thực. URL từ xa dùng HTTPS và API key của riêng nhà cung cấp.
