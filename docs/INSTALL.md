# Cài và sử dụng MangaT

[Giới thiệu](../README.vi.md) · [English quick start](../README.md) · [Mã nguồn app và extension](../runtime/)

## Cài từ GitHub Releases

Tải bộ cài CPU từ [MangaT Releases](https://github.com/TaiThanDen/MangaT/releases/latest) và dùng [tiện ích Chrome mới](https://github.com/TaiThanDen/MangaT/releases/latest/download/MangaT-Chrome.zip).

- **Windows 11 x64** · mở `MangaT-Setup-x64.exe`. Mở MangaT từ Start Menu hoặc shortcut Desktop.
- **Ubuntu Desktop x64** · chạy `sudo apt install ./mangat_amd64.deb` từ thư mục tải rồi mở MangaT trong danh sách ứng dụng.
- **Chrome** · cài app desktop trước để đăng ký native host. Giải nén `MangaT-Chrome.zip`, mở `chrome://extensions`, bật **Developer mode** rồi dùng **Load unpacked** để chọn thư mục `MangaT-Chrome`.

Trên trang đọc cuộn dọc của Comix, bấm **Dịch chương này** trong popup hoặc **Dịch chương này trong MangaT** ở menu chuột phải. Tiện ích xác định chương từ đường dẫn, tự cuộn để quét đủ ảnh, khôi phục vị trí đọc rồi gửi chương vào MangaT. Có thể đóng popup sau khi lượt quét được xác nhận và giữ tab chương đang mở. Trên trang bộ truyện, dùng **Tải nhiều chương**. Sau lần nhập tiếp theo từ bộ Comix đã bị tách, MangaT xếp các chương cũ về chung một bộ và giữ tiến độ đọc cùng bản dịch đã lưu.

### Cập nhật app desktop

Với bản cài có trình cập nhật, MangaT kiểm tra bản phát hành ổn định khi mở app. Bạn cũng có thể bấm **Giới thiệu → Cập nhật phần mềm → Kiểm tra cập nhật**. Khi có bộ cài mới đã phát hành cho máy của bạn, bấm **Cập nhật ngay** trong popup. App hiển thị tiến độ tải, sau đó xác minh gói, đóng để cài và tự mở lại. Trên Ubuntu, hệ thống có thể yêu cầu xác thực quyền cài đặt. Chờ các tác vụ dịch hoặc nhập truyện hoàn tất trước khi cài.

Để bắt đầu dùng chức năng này trên máy đang có bản cũ, cài một lần bản MangaT đầu tiên có nút **Cập nhật ngay** từ [MangaT Releases](https://github.com/TaiThanDen/MangaT/releases). Các bản cài từ mã nguồn và bộ cài thiếu thông tin xác minh sẽ hiện **Mở trang phát hành**.

Các bước bên dưới dành cho bản cài từ mã nguồn.

### Chuyển cấu hình từ bản chạy mã nguồn sang bộ cài Ubuntu

Hai cách cài có thư mục cấu hình riêng. Nếu bản cài hỗ trợ nhập cấu hình, đóng mọi cửa sổ MangaT rồi chạy `mangat --import-settings /đường/dẫn/đến/runtime-cũ` trong Terminal. Lệnh nhập cấu hình, từ điển, hồ sơ API và tệp `.env` từ thư mục bạn chọn. Các tệp của bản cài sắp bị ghi đè được sao lưu trong thư mục dữ liệu cục bộ có quyền truy cập giới hạn. Mở lại MangaT để dùng cấu hình đã nhập.

## 1. Chuẩn bị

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

## 2. Cài app từ terminal

```bash
git clone https://github.com/TaiThanDen/MangaT.git
cd MangaT
bash scripts/install_linux.sh
```

[Script cài](../scripts/install_linux.sh) tải đúng [commit runtime được ghim](https://github.com/TaiThanDen/manga-translator-ui/commit/9835162372a386d1a40756a958ac6aa58db2bcea) và cài các phụ thuộc theo `uv.lock` vào `.venv`. Sau khi cài xong, tìm **MangaT** trong menu ứng dụng của Ubuntu. Script tạo mục `com.mangat.MangaT.desktop` trong `${XDG_DATA_HOME:-$HOME/.local/share}/applications` cho tài khoản đang dùng. Chạy lại script với đường dẫn cài phù hợp để cập nhật mục này nếu di chuyển runtime.

Có thể chạy lại cùng đường dẫn khi lần cài phụ thuộc bị ngắt. Nếu đường dẫn chứa checkout khác hoặc có sửa đổi trong file Git đang theo dõi, dùng một thư mục cài mới. Để xem lỗi khởi động trong terminal, chạy từ thư mục runtime đã chọn:

```bash
.venv/bin/python -m desktop_qt_ui.main
```

Máy có NVIDIA và driver tương thích có thể chọn `cuda13.0` hoặc `cuda12.6` thay cho `cpu`. Chạy từ repo **MangaT**. Chọn backend CPU nếu không chắc driver hỗ trợ phiên bản nào.

```bash
mangat_runtime="${XDG_DATA_HOME:-$HOME/.local/share}/mangat-runtime"
bash scripts/install_linux.sh "$mangat_runtime" cuda13.0
```

Một số model phát hiện chữ, OCR và xóa chữ được tải riêng khi chọn hoặc chạy chức năng cần chúng. Lần dịch đầu tiên có thể cần thêm thời gian và kết nối tới nguồn model. Cài thư viện Python và mở app vẫn thực hiện được trước khi có khóa API hay dữ liệu embedding.

Trong các bản có trình kiểm tra phát hành MangaT, mục **Giới thiệu → Cập nhật phần mềm** kiểm tra bản phát hành ổn định mới nhất. Thông báo chỉ xuất hiện khi bản phát hành có số phiên bản cao hơn bản đang chạy. Với bản cài từ mã nguồn, dùng **Mở trang phát hành** để xem hướng dẫn cài đặt. [Trang phát hành MangaT](https://github.com/TaiThanDen/MangaT/releases)

## 3. Kết nối extension Google Chrome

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

## 4. Đọc và dịch chương đầu tiên

1. Mở **Thư viện MangaT**, dán đường dẫn MangaDex rồi bấm **Nhập link**. Với link truyện, dùng **Lấy danh sách chương**, chọn chương, rồi **Tải / Đọc**.
2. Để dịch, mở **API Management** trong app và cấu hình trình dịch bạn có quyền sử dụng. Chọn cùng trình dịch trong cấu hình tác vụ. Có thể dùng OpenAI hoặc Gemini nếu tài khoản, model và endpoint hỗ trợ tác vụ đã chọn. Một số thao tác đối chiếu và bộ nhớ trong prototype dùng Gemini.
3. Trong Reader, chọn ngôn ngữ đích và **Dịch chương**. Khi một trang có bản dịch, bạn có thể chuyển giữa ảnh nguồn và ảnh kết quả. Khi dùng API trực tuyến, nội dung cần xử lý có thể được gửi đến nhà cung cấp đã cấu hình.

Đọc ảnh nguồn đã tải không cần khóa dịch. Giữ khóa trong cài đặt local. [Cấu hình API của runtime](../runtime/doc/en/API_CONFIG.md) · [Luồng sử dụng prototype](product/USER_FLOWS.md#mangadex-companion-prototype)

## 5. Thư viện SQLite và kho embedding

Trong bản có bước **Thêm ngữ cảnh bản dịch** khi mở lần đầu, chọn **Cài embedding** để tải kho tương thích và cài Qwen cục bộ khi cần. Kho và model tải khoảng 2,5 GB nếu cài cả hai. MangaT kiểm tra SHA-256 của gói kho và trọng số, lưu chúng trong thư mục dữ liệu embedding của người dùng, rồi tự nhận khi dịch trong Reader. Nếu đã có kho tương thích hoặc kết nối embedding được cấu hình, app dùng lại phần đó. Có thể bỏ qua và cấu hình thủ công theo hướng dẫn dưới đây.

| Dữ liệu | Cách dùng |
| --- | --- |
| **Thư viện app** | MangaT tự tạo `library.sqlite3` trong `${XDG_DATA_HOME:-$HOME/.local/share}/mangat` khi khởi động. Thư mục này lưu cùng assets, tiến độ đọc, ngữ cảnh và bản dịch đã lưu. |
| **Kho embedding nghiên cứu** | File `canonical_rag_v2_vec.sqlite3` nằm trên ổ MANGAT của dự án. App có thể đọc file tương thích để lấy ví dụ xưng hô và sắc thái tiếng Việt trong phạm vi thử nghiệm. |

Thoát MangaT rồi đặt `MANGAT_RAG_DB` thành đường dẫn tuyệt đối đến tệp SQLite vừa giải nén trước khi mở app.

**Ubuntu với bộ cài DEB**

```bash
MANGAT_RAG_DB="/path/to/canonical_rag_v2_vec.sqlite3" mangat
```

**Windows với bộ cài mặc định**

```powershell
$env:MANGAT_RAG_DB = 'C:\path\to\canonical_rag_v2_vec.sqlite3'
& "$env:LOCALAPPDATA\Programs\MangaT\MangaT.exe"
```

Kho embedding được mở ở chế độ chỉ đọc. Chọn file kho nghiên cứu bằng `MANGAT_RAG_DB`. `library.sqlite3` là thư viện riêng của mỗi người dùng. Kho nghiên cứu trên ổ MANGAT chứa OCR từ nguồn bên thứ ba và có bản tải riêng trên [GitHub Release v3.0.7](https://github.com/TaiThanDen/MangaT/releases/tag/v3.0.7). Nếu chưa có kho tương thích, bạn vẫn có thể nhập, đọc và dùng trình dịch đã cấu hình. [Phạm vi truy xuất](data/STORAGE.md#observed-research-vector-store) · [Phạm vi dữ liệu được đưa lên repo](data/STORAGE.md#public-repository-boundary)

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
