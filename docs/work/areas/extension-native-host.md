# Trình duyệt: extension Chrome và native host

Cập nhật: 2026-11-30. Khảo sát chỉ đọc mã và tài liệu trên nhánh `codex/chapter-continuation`. Không chạy extension, native host, app Qt hay test nào, và không gọi mạng. Thư mục `runtime/` là checkout riêng (fork `TaiThanDen/manga-translator-ui`), hiện chưa được Git của repo tài liệu này theo dõi.

Nhãn trạng thái dùng theo [quy tắc tài liệu](../../README.md): **Implemented** (mã có và được ghi nhận), **Proposed**, **Captured requirement**, **Open**.

## Mục tiêu

Yêu cầu đã ghi nhận trong [decision register](../../decisions/DECISIONS.md):

- D-020 (Captured requirement): app desktop có tiện ích trình duyệt đi kèm để đưa nhanh trang hoặc series vào app.
- D-038 (Captured requirement): người dùng có thể cấp thêm bản tiếng Việt làm bản tham khảo qua tiện ích khi đọc bản tiếng Anh.

Tài liệu này chỉ tổng hợp hiện trạng của phần trình duyệt, gồm cái đã có mã, cái có bằng chứng, rủi ro và việc còn thiếu. Hành vi sản phẩm vẫn do [USER_FLOWS](../../product/USER_FLOWS.md#mangadex-companion-prototype) và [SOURCES](../../data/SOURCES.md) sở hữu.

## Hiện trạng

### Luồng từ MangaDex đến app

1. **Trang MangaDex.** Người dùng bấm chuột phải trên trang, liên kết hoặc ảnh tại `mangadex.org` và chọn **Dịch trong MangaT** hoặc **Lưu làm bản tham khảo trong MangaT**. Hoặc mở popup và dán hai link chapter (bản Anh và bản Việt).
2. **Service worker** (`runtime/mangat_extension/worker.js`) lấy ID từ link. Nó gọi API công khai MangaDex để lấy tên truyện và tên file bìa, timeout 4,5 giây. Lỗi bước này bị bỏ qua và `metadata` thành `null`. Sau đó nó gọi `chrome.runtime.sendNativeMessage("com.mangat.library", {kind, id, role, metadata})`.
3. **Native host** (`runtime/desktop_qt_ui/mangat_native.py`) do Chrome khởi chạy qua stdio, khung gồm 4 byte độ dài rồi JSON. Host làm lần lượt các việc sau:
   - Kiểm tra origin của tiện ích.
   - Giới hạn kích thước 65536 byte.
   - Chỉ nhận `kind` là `title`, `chapter` hoặc `pair`.
   - Gọi `enqueue()` để ghi một dòng vào bảng `inbox` của SQLite.
   - Bật app Qt thành tiến trình tách rời, rồi trả `{"ok": true}`.
4. **App Qt** (`runtime/desktop_qt_ui/ui/mangat_library.py`): `poll()` lấy việc `pending` cũ nhất và chạy `MangaDex.process(job)` ở luồng nền, mỗi lần một việc. Khi xong nó ghi `done` hoặc `failed` (lỗi cắt còn 500 ký tự), rồi mở chương hoặc làm mới danh sách truyện.
5. **Nhập dữ liệu** (`runtime/desktop_qt_ui/mangat_store.py`):
   - `title`: tải danh sách bản phát hành (feed) của truyện, chưa tải ảnh trang.
   - `chapter`: tải ảnh các trang vào `ROOT/pages/<chapter>/<hash>/` và bìa vào `ROOT/covers/`.
   - `pair`: kiểm tra cùng truyện, một bản `en` và một bản `vi`, cùng số chương. Sau đó tải cả hai bản và ghi bảng `edition_pairs`.

`ROOT` lấy từ `MANGAT_LIBRARY_DIR`, nếu không có thì `XDG_DATA_HOME/mangat`, nếu không có nữa thì `~/.local/share/mangat`.

### File và thành phần chính

| File | Thành phần | Vai trò |
| --- | --- | --- |
| `runtime/mangat_extension/manifest.json` | MV3, quyền `contextMenus` và `nativeMessaging`, `host_permissions` chỉ gồm `https://api.mangadex.org/*`, trường `key` cố định | Khai báo quyền; `key` giúp ID tiện ích ổn định để host đối chiếu |
| `runtime/mangat_extension/worker.js` | `onInstalled` tạo hai menu (giới hạn `documentUrlPatterns` ở `mangadex.org`), `target(url)`, `lookup(path)`, `metadata(item)`, `onClicked` | Nhận diện link, lấy metadata, gửi native message, đặt badge `OK` hoặc `!` |
| `runtime/mangat_extension/status.html`, `status.js` | Popup, `idFromLink`, form cặp Anh–Việt | Hiển thị trạng thái lấy từ tiêu đề action; gửi `kind: pair` |
| `runtime/desktop_qt_ui/mangat_native.py` | `origin()`, `install()` (cờ `--register-chrome`), `handle(caller)` | Tính origin từ `key`, ghi manifest host, xử lý một thông điệp rồi thoát |
| `runtime/desktop_qt_ui/mangat_store.py` | `database()`, `enqueue()`, `asset_url()`, lớp `MangaDex` (`api`, `image`, `work`, `chapter`, `catalog`, `pair`, `process`) | Schema SQLite, hàng đợi, tải dữ liệu có kiểm soát |
| `runtime/desktop_qt_ui/ui/mangat_library.py` | `poll()`, `import_job()`, `show_inbox()`, `refresh_works()` | Lấy việc từ hàng đợi, chạy nền, hiển thị trạng thái |
| `runtime/desktop_qt_ui/main.py` | Hàm `main`, khối `sys.platform.startswith("linux")` dùng `fcntl.flock` trên `ROOT/app.lock` | Chỉ cho một thể hiện app chạy, và chỉ trên Linux |

### Ràng buộc an toàn đã có trong mã

Phần này mô tả đúng những gì đọc được, không phải đánh giá bảo mật tổng thể.

- **Extension:**
  - Quyền tối thiểu: không khai báo `tabs`, `cookies`, `scripting`, `webRequest` và không có content script.
  - Chỉ nhận link khớp mẫu `https://mangadex.org/(title|chapter)/<uuid>`.
- **Host:**
  - Đối chiếu origin với giá trị tính từ `key` trong manifest, bên cạnh `allowed_origins` do Chrome áp dụng.
  - Giới hạn kích thước thông điệp.
  - Kiểm tra `kind` và `role`.
  - ID phải khớp mẫu UUID chữ thường; truy vấn SQL dùng tham số.
  - Lệnh bật app dùng đối số cố định, không ghép chuỗi từ dữ liệu của extension.
- **Phía tải dữ liệu** (`MangaDex`):
  - Không theo chuyển hướng HTTP.
  - `asset_url()` chỉ cho phép HTTPS tới `uploads.mangadex.org`, `mangadex.network` và `*.mangadex.network`; cấm tài khoản, cổng lạ, query và fragment.
  - Giới hạn phản hồi API 4 MB, ảnh 24 MB và 32 triệu điểm ảnh.
  - Tối đa 500 trang mỗi chương.
  - Tên file phải khớp mẫu và được kiểm tra bằng Pillow trước khi ghi.
  - `trust_env = False`, nên bỏ qua biến môi trường proxy.
- Chương có `externalUrl` bị từ chối với thông báo rõ ràng.

### Giới hạn của khảo sát này

- Chưa thấy trong mã đã đọc đoạn khởi tạo `QTimer` gọi `poll()`; việc `poll()` được gọi định kỳ là suy ra từ cấu trúc, chưa xác minh trực tiếp.
- Chưa kiểm tra bit thực thi của `mangat_native.py`, sự tồn tại của `runtime/.venv`, hay file host đã được đăng ký trên máy.
- Chưa chạy test nào. Các đánh giá "đã chạy được" bên dưới dựa trên ghi chép trong tài liệu, không phải kết quả chạy lại.

## Đã xong

| Hạng mục | Trạng thái | Bằng chứng |
| --- | --- | --- |
| Menu chuột phải trên MangaDex gửi chương hoặc truyện sang app | Implemented (prototype, Chrome trên Linux) | `runtime/mangat_extension/worker.js`; mô tả trong [USER_FLOWS](../../product/USER_FLOWS.md#mangadex-companion-prototype) |
| Native host nhận thông điệp, đăng ký bằng `--register-chrome`, kiểm tra origin | Implemented (prototype) | `runtime/desktop_qt_ui/mangat_native.py` |
| Handoff thật từ trình duyệt vào app | Có ghi chép xác minh thủ công | [STATUS](../STATUS.md), mục Proposed technical baseline: host và extension chưa đóng gói đã được kiểm tra trong profile Chrome của người dùng; một bản phát hành MangaDex được nhập với đủ 31 trang theo thứ tự và bìa lưu cục bộ. Chưa tái lập trong khảo sát này |
| Hàng đợi `inbox`, nhập nền, trạng thái đang chờ, đã nhập, lỗi, xem hàng đợi trong app | Implemented (prototype) | `runtime/desktop_qt_ui/mangat_store.py`, `runtime/desktop_qt_ui/ui/mangat_library.py` |
| Nhập cặp Anh–Việt qua popup và thư viện | Implemented (prototype) | `status.js`, `MangaDex.pair`; [USER_FLOWS](../../product/USER_FLOWS.md) mục Other editions |
| Git: các file extension, host, store, thư viện đã commit trong checkout `runtime/` | Có | Commit `b8169633` (Checkpoint MangaT reader and browser companion) và `833ad091` (Add paired edition continuation and chapter memory); `git status` cho các file này không báo thay đổi chưa commit |

**Không có bằng chứng kiểm thử tự động** cho phần trình duyệt. `runtime/test/test_mangat_continuation.py` (126 dòng) kiểm tra ngữ cảnh chương tiếp nối, lời nhắc dịch, sidecar và tóm tắt chương. Nó không gọi `mangat_native`, `enqueue`, `asset_url`, `MangaDex.pair` hay `origin()`. `test_paddleocr_vl_native_loader.py` thuộc phần OCR và không liên quan. Không có test JavaScript nào cho extension.

## Chưa xong

- **Series download — Captured requirement (D-020), chưa Implemented.** Extension hiện chỉ có `title`, và app xử lý bằng cách tải danh sách bản phát hành, chưa tải ảnh. Chưa có thao tác chọn ngôn ngữ, nhóm dịch, khoảng chương hay tải cả bộ. [USER_FLOWS](../../product/USER_FLOWS.md) cũng nói app không tự quét cả miền. Chương kế tiếp được tải qua hàng đợi sẵn có khi đọc.
- **Đa nguồn — Proposed.** Các regex `mangadex.org` được cố định trong `worker.js`, `status.js` và `mangat_store.py` (`URL`, `asset_url`). [SOURCES](../../data/SOURCES.md) nêu hướng "extension capture hội tụ về cùng hợp đồng nhập dữ liệu" nhưng chưa có giao diện adapter. Nguồn tiếp theo chưa được quyết định (Open).
- **Cặp bản phát hành chỉ hỗ trợ en và vi** (`MangaDex.pair` kiểm tra cứng `translatedLanguage`). Mapping chương bị chia nhỏ và panel-level alignment vẫn là Proposed theo USER_FLOWS.
- **Cài đặt:**
  - `install()` chỉ ghi manifest host vào `~/.config/google-chrome/NativeMessagingHosts/` (hoặc `$XDG_CONFIG_HOME`). Không có Chromium, Brave, Edge, bản Flatpak hoặc Snap, macOS, Firefox.
  - Không có đăng ký Registry và wrapper cho Windows.
  - Không có lệnh gỡ đăng ký.
  - Extension vẫn phải nạp thủ công ở dạng unpacked; chưa có gói phát hành hoặc Chrome Web Store.
- **Windows:**
  - `handle()` đòi `runtime/.venv/bin/python`; đường dẫn Windows là `.venv/Scripts/python.exe`.
  - `start_new_session=True` chỉ có nghĩa trên POSIX.
  - Khoá một thể hiện (`fcntl`) chỉ chạy trên Linux, nên trên hệ khác mỗi lần gửi có thể mở thêm một app.
  - `ROOT` mặc định `~/.local/share/mangat` không phải vị trí chuẩn của Windows.
  - Các script `Win-*.bat` kế thừa từ upstream không đăng ký host.
- **Phản hồi trạng thái cho người dùng:** extension chỉ cho biết đã xếp hàng. Badge `OK` không phải là đã tải xong. Thông báo lỗi nằm trong tiêu đề action và popup, không có thông báo hệ thống. Badge cũng không bị xoá.
- **Docs chưa đồng bộ:** mục Current state của [STATUS](../STATUS.md) vẫn ghi "no runnable app" trong khi các đoạn sau mô tả prototype chạy được. USER_FLOWS chỉ nói Chrome trên Linux. Đây là điểm cần chủ sở hữu tài liệu chỉnh; khảo sát này không sửa.

## Rủi ro

| Mức | Rủi ro | Chi tiết và căn cứ |
| --- | --- | --- |
| Cao | Host chết im lặng khi SQLite lỗi | `except` trong `mangat_native.py` chỉ bắt `ValueError`, `OSError`, `TypeError`, `AttributeError`. `sqlite3.Error` (ví dụ DB đang bị khoá khi app ghi) không được bắt, host thoát không trả JSON và Chrome chỉ báo "Native host has exited". Không thấy `timeout` tường minh khi mở DB |
| Cao | Không có test tự động cho đường nhận thông điệp, kiểm tra origin và `asset_url` | Các điểm này là ranh giới tin cậy quan trọng nhưng chỉ có bằng chứng thủ công |
| Cao | Hỏng ngầm khi chuyển máy hoặc di chuyển thư mục | Manifest host ghi đường dẫn tuyệt đối của script, và `RUNTIME` suy từ vị trí file. Host và app phải cùng nhìn thấy `ROOT`; nếu Chrome và app có biến môi trường `MANGAT_LIBRARY_DIR` hoặc `XDG_DATA_HOME` khác nhau thì việc được xếp vào một DB mà app không đọc |
| Trung bình | Việc dở khi app thoát đột ngột | Bảng `inbox` chỉ có `pending`, `done`, `failed`; không có `processing`. Việc đang chạy khi app tắt vẫn `pending` và sẽ chạy lại. Chưa có chính sách thử lại hay nút thử lại trong UI, trừ việc gửi lại sẽ đặt `failed` hoặc `done` về `pending` |
| Trung bình | Tải xuống tuần tự, chưa thấy giới hạn tốc độ hay backoff | 429 chỉ trả lỗi "thử lại sau". Chưa đối chiếu quy định sử dụng API và mạng phân phối ảnh của MangaDex vì khảo sát không gọi mạng; cần kiểm tra trước khi làm tải hàng loạt |
| Trung bình | Feed không lọc ngôn ngữ | `MangaDex.catalog` tải toàn bộ bản phát hành, tối đa 10.000, kể cả ngôn ngữ không cần |
| Trung bình | Dữ liệu từ extension được ưu tiên hơn API | `MangaDex.work` dùng tên truyện từ extension nếu ID khớp. Tên bị cắt 4000 ký tự và tên file bìa được kiểm tra bằng regex nên rủi ro thấp, nhưng nguyên tắc coi dữ liệu ngoài chỉ là dữ liệu cần được áp dụng nhất quán |
| Trung bình | Quyền `host_permissions` cho API MangaDex | Dùng để lấy tên và bìa ở phía trình duyệt, trong khi app cũng tự gọi API. Có thể là quyền thừa nếu bỏ bước này |
| Thấp | Trình duyệt hoặc vùng khác | Mẫu `mangadex.org` loại các tên miền phụ hoặc mirror; hợp lý cho bảo mật nhưng cần ghi rõ để người dùng không nhầm |
| Thấp | Cướp tiêu điểm | `poll()` đưa cửa sổ app lên trước mỗi khi có việc mới |
| Thấp | Proxy | `trust_env = False` bỏ qua proxy hệ thống; người dùng sau proxy sẽ không tải được |
| Thấp | Chuyển hướng CDN | Không theo chuyển hướng là chủ ý an toàn nhưng một phản hồi 3xx hợp lệ sẽ thành lỗi "HTTP 3xx" |

## Checklist

Thứ tự theo mức ưu tiên, từ trên xuống. Không có mục nào được đánh dấu xong vì khảo sát này chỉ đọc mã.

### P0: trước khi coi là dùng được ổn định

- [ ] Viết test tự động không cần mạng và không cần Chrome cho phía host và store:
  - `origin()` có khớp ID mong đợi.
  - `handle()` với stdin giả: origin sai, độ dài 0 hoặc quá lớn, `kind` sai, thiếu `reference`.
  - `enqueue()`: bản ghi trùng, hai bản phát hành giống nhau.
  - `asset_url()`: host lạ, cổng khác, có query.
  - `MangaDex.chapter` và `MangaDex.pair` với API giả.
- [ ] Bắt mọi lỗi (gồm `sqlite3.Error`) trong host và luôn trả JSON lỗi; đặt `timeout` khi mở SQLite; ghi log lỗi của host vào `ROOT` mà không ghi nội dung nhạy cảm.
- [ ] Viết quy trình cài đặt và gỡ có thể lặp lại cho Linux (kiểm tra bit thực thi, `runtime/.venv`, đường dẫn Chrome, Chromium, Brave, Edge), kèm lệnh gỡ đăng ký.
- [ ] Làm rõ trạng thái cho người dùng: tách "đã xếp hàng" khỏi "đang tải, xong, lỗi" và báo lỗi host không chạy được ở nơi dễ thấy.

### P1: cần cho yêu cầu D-020

- [ ] Định nghĩa hợp đồng tải series: chọn ngôn ngữ, nhóm dịch, khoảng chương; hàng đợi có tiến độ, huỷ, tiếp tục; giới hạn đồng thời; backoff và xử lý 429. Cần chủ dự án cho phép trước khi gọi mạng thật.
- [ ] Lọc ngôn ngữ cho `catalog` và phân biệt "đã có danh sách" với "đã tải ảnh".
- [ ] Cải thiện xử lý lỗi: phân loại lỗi (mạng, 429, chương ngoài MangaDex, địa chỉ ảnh hết hạn), thử lại có giới hạn, trạng thái `processing`, nút thử lại trong UI.
- [ ] Hỗ trợ Windows và macOS (nếu thuộc phạm vi): Registry và wrapper cho host, đường dẫn Python theo hệ điều hành, khoá một thể hiện không dùng `fcntl`, `ROOT` theo chuẩn từng hệ. Kiểm thử trên máy thật.
- [ ] Rà lại quyền: ghi lý do từng quyền, cân nhắc bỏ `host_permissions` nếu app tự lấy metadata, coi `metadata` từ extension chỉ là gợi ý, giới hạn kích thước và kiểu của nó.

### P2: mở rộng

- [ ] Giao diện adapter nguồn, hội tụ về một hợp đồng nhập dữ liệu như [SOURCES](../../data/SOURCES.md) mô tả. Chờ quyết định nguồn kế tiếp (Open).
- [ ] Hỗ trợ Chromium, Brave, Edge (cùng manifest, đường dẫn đăng ký khác) và đánh giá Firefox (cần `allowed_extensions` và manifest riêng).
- [ ] Đóng gói extension (zip hoặc Chrome Web Store), nâng version, và quy ước quản lý `key` để ID ổn định; không đưa khoá riêng hoặc phiên trình duyệt vào Git.
- [ ] Đồng bộ [STATUS](../STATUS.md) và [USER_FLOWS](../../product/USER_FLOWS.md) với hiện trạng (mâu thuẫn "no runnable app", phạm vi "Chrome trên Linux"). Việc này thuộc chủ sở hữu tài liệu.

### P3: hoàn thiện

- [ ] Cấu hình proxy tuỳ chọn thay cho `trust_env = False`.
- [ ] Không cướp tiêu điểm cửa sổ khi có việc nền; xoá hoặc cập nhật badge.
- [ ] Cân nhắc kết nối bền (`connectNative`) nếu cần phản hồi tiến độ theo thời gian thực.
