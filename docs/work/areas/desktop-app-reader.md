# Khảo sát app desktop Qt: thư viện, reader, dịch, editor, cài đặt

Cập nhật: 2026-11-30. Phạm vi: `runtime/` (fork `hgmzhn/manga-translator-ui`, remote `upstream`; bản fork `TaiThanDen/manga-translator-ui`, remote `origin`). Khảo sát chỉ đọc mã, bằng đọc tĩnh. Không chạy app GUI, không chạy test, không gọi mạng. Mọi đường dẫn bên dưới tính từ `runtime/`.

Mốc mã: HEAD `833ad091` (Add paired edition continuation and chapter memory). Working tree đang có thay đổi chưa commit ở `desktop_qt_ui/app_logic.py`, `mangat_continuation.py`, `mangat_memory.py`, `manga_translator/config.py`, `manga_translator.py`, `translators/common.py`, `utils/batch_skip.py`, `utils/textblock.py`, `config/config-example.json` và `test/test_mangat_continuation.py`. Phần nội dung chưa commit không được đọc kỹ, nên kết luận dưới đây theo HEAD cộng với phần đã đọc.

## Mục tiêu

Xác định yêu cầu trong [REQUIREMENTS](../../product/REQUIREMENTS.md) và [USER_FLOWS](../../product/USER_FLOWS.md) nào đã có trong code app desktop, nào chưa. Tách phần code gốc của fork với phần MangaT thêm. Chỉ ra file/lớp chính, test hiện có, rủi ro và thứ tự việc cần làm. Tài liệu này không mô tả kế hoạch như đã triển khai.

## Hiện trạng

### Phần code gốc của fork (upstream)

| Thành phần | Bằng chứng |
| --- | --- |
| Cửa sổ chính Fluent `MainWindow`, đăng ký các trang: translation, settings, env (API), prompts, replacements, rich_text_rules, batch_edit, about | `desktop_qt_ui/ui/main_window.py` (`_register_main_interfaces`, `_switch_main_page`) |
| Màn hình dịch/danh sách file, kéo thả file/thư mục | `desktop_qt_ui/ui/main_page/`, `ui/widgets/file_workspace.py` (`setAcceptDrops`, `dropEvent`), `ui/widgets/file_list_view.py` |
| Nhập PDF, EPUB (chỉ trích ảnh), CBZ, CBR, ZIP | `desktop_qt_ui/utils/archive_extractor.py` (`ARCHIVE_EXTENSIONS`, các hàm `extract_images_from_*`) |
| Editor nâng cao: vùng chữ, mask, inpaint, rich text, undo, xuất, phím tắt | `desktop_qt_ui/ui/editor/` (`view.py`, `graphics_view*.py`, `shortcut_manager.py`), `desktop_qt_ui/editor/` (`editor_controller.py`, `commands.py`, `document_state.py`, `session.py`), `ui/widgets/property_panel.py`, `region_list_view.py` |
| Cài đặt, quản lý API, prompt, quy tắc thay thế, rich text, batch edit | `ui/main_page/pages/*.py`, `ui/main_page/settings_tab_layout.json`, `dynamic_settings.py`, `env_management.py`, `services/config_service.py` |
| Dịch phía engine: detect/OCR/inpaint/render, các translator | `manga_translator/` |
| Nhiều bản địa hóa (en, es, ja, ko, zh_CN, zh_TW; không có vi) | `desktop_qt_ui/locales/` |
| Bộ test upstream (khoảng 90 file) | `test/test_*.py`, chủ yếu editor, render, OCR, config |

### Phần MangaT thêm (hai commit `b8169633`, `833ad091`)

Tổng cộng 12 file ngoài tiện ích, +2261 dòng, và 4 file extension (112 dòng).

| Thành phần | File chính | Ghi chú |
| --- | --- | --- |
| Tab **Thư viện MangaT** (ba tab con: Truyện, Đọc, Ngữ cảnh) | `desktop_qt_ui/ui/mangat_library.py` (1073 dòng, lớp `Library`, `LibraryTabs`, `ReaderCombo`) | Gắn vào `MainWindow` bằng 3 dòng ở `ui/main_window.py`. Là một lớp lớn, gom UI, nhập, đọc, dịch, bộ nhớ |
| Reader dạng dải cuộn, nạp ảnh lười | `desktop_qt_ui/ui/mangat_reader_strip.py` (`ReaderStrip`, `fit_size`) | Cuộn dọc và cuộn ngang |
| Kho dữ liệu cục bộ SQLite và client MangaDex | `desktop_qt_ui/mangat_store.py` (`database`, `enqueue`, `MangaDex`, `order`, `eligible_memory`) | Bảng: inbox, works, chapters, memory, translations, memory_sources, edition_pairs, continuation_snapshots, chapter_summaries, contrast_notes, reader_previews, chapter_memory_jobs. Dữ liệu ở `$XDG_DATA_HOME/mangat` hoặc `MANGAT_LIBRARY_DIR` |
| Native host cho Chrome | `desktop_qt_ui/mangat_native.py` (`install`, `handle`) | Đăng ký chỉ ở `~/.config/google-chrome/NativeMessagingHosts`, kiểm tra origin, giới hạn 64 KiB |
| Extension Chrome | `mangat_extension/` (`manifest.json`, `worker.js`, `status.html`, `status.js`) | Menu chuột phải trên MangaDex. Chi tiết nằm ở [extension-native-host](extension-native-host.md) |
| Bộ nhớ/ngữ cảnh từ OCR | `desktop_qt_ui/mangat_memory.py` (`read_pages`, `sample_pages`, `parse_notes`, `extract`, `save_notes`) | Chỉ hỗ trợ translator OpenAI hoặc Gemini |
| Ngữ cảnh nối chương, ghép cặp Anh–Việt, dịch thử trang | `desktop_qt_ui/mangat_continuation.py` (`continuation_context`, `snapshot`, `match_pages`, `compare`, `preview`, `publish_chapter`) | Chi tiết ở [translation-continuation-pipeline](translation-continuation-pipeline.md) |
| Chỗ móc vào code gốc | `desktop_qt_ui/main.py` (+12, khóa `fcntl` một instance, chỉ Linux), `app_logic.py` (+40, `start_library_translation`), `manga_translator/config.py` (+1, `TranslatorConfig.mangat_context`), `manga_translator/translators/common.py` (+12, chèn JSON ngữ cảnh vào prompt) | Sửa nhỏ, nằm trong code upstream, dễ xung đột khi đồng bộ upstream |

### Hành vi reader (theo mã)

- **Chế độ đọc:** một trang, cuộn dọc, cuộn ngang (`build_reader`, `ReaderStrip.configure`).
- **Fit:** vừa màn hình, vừa chiều rộng, vừa chiều cao, tỷ lệ gốc (`fit_size`).
- **Chiều đọc:** trái sang phải hoặc phải sang trái. `key_page` đảo hướng Trái/Phải khi RTL, trừ chế độ cuộn dọc.
- **Đọc liên tục:** `ReaderStrip` nạp ảnh theo vùng nhìn thấy và theo dõi trang hiện tại (`update_visible`, `follow_strip`).
- **Sang chương:** `move_page` ở trang cuối/đầu chuyển qua `move_chapter`. Nếu chương kế chưa có thì gọi `queue("catalog", …)` rồi chuyển chương (`catalog_jump`).
- **Resume:** cột `chapters.resume` ghi trang đang đọc mỗi lần `show_page`; `QSettings("MangaT","Reader")` giữ `lastRead/<work>`; nút **Đọc tiếp** (`resume_work`).
- **Tùy chọn đọc** lưu bằng `QSettings` (`reader_option`).
- **Phím tắt** (`QShortcut`, ngữ cảnh `WidgetWithChildrenShortcut`): Left/Right, A/D, PgUp/PgDn, Home/End, `[`/`]`, Ctrl+Left/Right, F (ẩn/hiện bảng đọc).
- **Chuyển bản nguồn/bản dịch:** combo `version` theo bảng `translations`; trang chưa dịch hiển thị bản nguồn kèm ghi chú (`render_page`).
- **Thanh trượt tiến độ**, bộ chọn trang, bộ chọn chương.

### Hành vi dịch (theo mã)

- **Dịch chương:** `Library.translate` gọi `app_logic.start_library_translation`. Bản đã dịch lưu theo chương, ngôn ngữ, revision tại `ROOT/translations/<chapter>/<lang>/<revision>`.
- **Chặn chạy song song:** nếu đang có tác vụ thì hiện hộp thoại và từ chối.
- **Tiến độ và hủy:** thanh tiến độ và nút **Dừng** (`cancel_task`). Không có tạm dừng.
- **Ngữ cảnh MangaT:** chỉ translator openai, openai_hq, gemini, gemini_hq dùng; translator khác bỏ qua và app báo thế. Dịch thử trang dùng Gemini.
- **Liên tục theo trang** (`mangat_page_continuity`): chỉ khi đích là VIN và translator thuộc nhóm trên.

## Ma trận yêu cầu → trạng thái

Quy ước: **Đã có** = có luồng chạy được theo mã; **Một phần** = có nhưng thiếu so với yêu cầu; **Chưa** = chưa thấy trong mã. Đây là đánh giá tĩnh, chưa được kiểm chứng bằng chạy thật hay benchmark chất lượng.

### Yêu cầu chức năng

| ID | Trạng thái | Nhận xét và bằng chứng |
| --- | --- | --- |
| FR-01 Nhập URL/nội dung cục bộ | Một phần | URL: chỉ MangaDex (regex `URL` trong `mangat_store.py`; `import_url`). Cục bộ: ảnh, thư mục, PDF/EPUB/CBZ/CBR/ZIP qua màn hình dịch của upstream, không đi vào thư viện/reader MangaT. Chưa có adapter nguồn khác |
| FR-02 Chọn ngôn ngữ nguồn/đích, cho phép chưa rõ ngôn ngữ gốc | Một phần | Chọn ngôn ngữ đích (`self.target`). Có cột `works.original_lang` và `chapters.language`, nhưng chưa thấy UI chọn ngôn ngữ nguồn hay trạng thái "chưa rõ gốc" |
| FR-03 Dịch trang/chương/khoảng, có tiến độ, tạm dừng, tiếp tục | Một phần | Có dịch cả chương, tiến độ, Dừng. Chưa thấy chọn khoảng trang, tạm dừng hay tiếp tục từ checkpoint bền vững |
| FR-04 Đọc nguồn/bản dịch/so sánh, giữ vị trí | Một phần | Chuyển nguồn↔bản dịch giữ nguyên trang; vị trí lưu theo chương. Chưa có chế độ so sánh cạnh nhau |
| FR-05 Tự dọn chữ và dàn chữ lời thoại | Một phần | Do pipeline upstream (`manga_translator/`); MangaT chỉ gọi, chưa có benchmark riêng |
| FR-06 Giữ nhấn mạnh, cỡ, màu, kiểu | Một phần | Có rich text và quy tắc rich text của upstream (`ui/main_page/pages/rich_text_rules_page.py`, `test_rich_text_*`). Chưa xác minh mức "tự ước lượng" |
| FR-07 Bong bóng nối/chồng/lớn, chú thích | Một phần | Xử lý từ engine upstream (`test_per_block_inpainting`, `test_yolo_obb_*`); chưa xác minh với kịch bản của yêu cầu |
| FR-08 Giải thích thuật ngữ, sửa nhanh câu/tên | Một phần | Tab **Ngữ cảnh** quản lý thuật ngữ; editor sửa vùng chữ. Chưa có giải thích thuật ngữ theo yêu cầu ngay trên vùng đã chọn trong reader |
| FR-09 Nhân vật, giọng, quan hệ, quy tắc xưng hô | Một phần | Loại ghi chú `address`, `term`, `style` (`KINDS`); xưng hô có hướng "A → B" (có test). Chưa có mô hình nhân vật hay quy tắc theo mốc thời gian đầy đủ |
| FR-10 Truy xuất cảnh/sự kiện có dẫn chứng và niên biểu | Một phần | `continuation_context` lấy cửa sổ năm chương, lọc theo `known_from`, có `memory_sources` (trích dẫn, trang, model). Chưa thấy chỉ mục vector hay truy xuất ngữ nghĩa; chưa thấy UI kiểm tra/chỉnh bộ nhớ ngoài danh sách ghi chú |
| FR-11 Nhập bản dịch cũ/ấn bản ngôn ngữ khác | Một phần | **Nhập cặp Anh–Việt** (`import_pair`, `edition_pairs`), bản tham khảo, OCR bản tham khảo. Chưa có nhập glossary/lịch sử, chưa có căn chỉnh theo panel |
| FR-12 Phân biệt bản gốc và bản dịch trung gian | Chưa | Có `works.original_lang` nhưng chưa thấy chỉ báo "relay" hay bằng chứng căn chỉnh trong UI |
| FR-13 Giữ tài sản nguồn, revision, lớp không phá hủy | Một phần | Ảnh nguồn giữ nguyên; bản dịch tách thư mục theo revision; **Bản nguồn** khôi phục xem gốc. Editor upstream có lịch sử/lớp. Chưa có kiểm tra revision trong thư viện |
| FR-14 Đánh dấu trung thực vùng không đọc được/thất bại | Chưa | Chưa thấy hàng đợi hay chỉ báo vùng lỗi trong reader. Chỉ có thông báo ảnh không mở được |
| FR-15 Novel: tường thuật/đối thoại, văn phong | Chưa | EPUB chỉ được trích ảnh (`archive_extractor.py`). Có ghi chú loại `style` cho bộ truyện, không có luồng văn bản |
| FR-16 Giải thích và điều khiển dùng mạng/model | Một phần | Nút **Cấu hình API** chuyển tới trang env; thiết lập nhà cung cấp upstream. Chưa có giải thích dùng mạng/model trong luồng đọc |

### Luồng người dùng

| Luồng | Trạng thái | Nhận xét |
| --- | --- | --- |
| Không gian làm việc (địa chỉ, sidebar công cụ, nguồn/dịch/so sánh) | Một phần | Có bảng đọc thu gọn (F) với ngôn ngữ, dịch, tiến độ. Không có trình duyệt nguồn tích hợp, không có so sánh |
| URL flow | Một phần | MangaDex qua link dán, menu Chrome, hàng đợi (`show_inbox`). Trang dịch xong đọc được khi còn chạy: chưa xác minh (ảnh dịch ghi vào `translations` qua `record_output`, và `refresh_versions` chạy theo từng file) |
| Companion extension | Một phần | Chrome trên Linux, chỉ MangaDex. Menu: **Dịch trong MangaT**, **Lưu làm bản tham khảo trong MangaT** |
| Thư viện | Đã có | Nhóm theo bộ, ảnh bìa, lọc ngôn ngữ, nhóm dịch, chương đã tải |
| Reader (fit, hướng, cuộn liên tục, resume, phím tắt) | Đã có | Xem mục hành vi reader. Vẫn chưa kiểm thử tự động |
| Luồng file cục bộ | Một phần | Có trong màn hình upstream. Chưa nối vào reader/thư viện MangaT |
| Quyết định dịch không gián đoạn | Một phần | Dịch không hỏi người dùng. Chỉ báo bất định hoặc fallback chưa thấy |
| Sửa nhanh | Một phần | Sửa vùng trong editor; chưa có phạm vi "một lần xuất hiện" so với "quy ước dự án" |
| Editor nâng cao | Đã có (upstream) | Vùng, mask, văn bản dịch, thuộc tính render. Thiếu: người nói/người nghe, thứ tự đọc tường minh, bằng chứng, xưng hô, văn phong theo dự án |
| Ấn bản khác | Một phần | Prototype ghép cặp Anh–Việt, dịch thử bằng Gemini; chưa có chuyển ấn bản tự động |
| Điều khiển reader so với thiết lập hệ thống | Một phần | Có nút **Cấu hình API**. Chưa kiểm tra việc ẩn tham số nâng cao |
| AC-12 Chuyển Reader↔Editor giữ dự án, vùng, vị trí | Chưa | Reader MangaT và editor upstream là hai nơi riêng, chưa thấy cầu nối |

## Test hiện có

- **MangaT:** chỉ `test/test_mangat_continuation.py`, 6 test: cửa sổ năm chương, ghép cặp ảnh cần đối chứng, ghi chú ngắn của bản tham khảo, prompt trang giữ xưng hô có hướng, sidecar/resume theo văn bản trước dàn chữ, xuất bản tóm tắt một lần. Chưa chạy trong phiên khảo sát này.
- **Chưa có test** cho `mangat_library.py`, `mangat_reader_strip.py`, `mangat_store.py`, `mangat_native.py`, `mangat_memory.py`, `worker.js`. Tìm các tên module này trong `test/` chỉ khớp với `test_mangat_continuation.py`.
- **Upstream:** khoảng 90 file test, trong đó khoảng 18 file về editor/tương tác; không bao phủ reader MangaT.

## Rủi ro

1. **Không có test UI cho reader/thư viện/store/native host:** thay đổi dễ gây hồi quy. Bằng chứng: mục Test.
2. **Một lớp `Library` 1073 dòng:** trộn UI, nhập, dịch, bộ nhớ, truy cập DB; khó kiểm thử và khó nối với editor.
3. **Ghi SQLite ở luồng UI mỗi lần chuyển trang** (`show_page` thực hiện `UPDATE chapters SET resume`). Có thể giật khi lật nhanh hoặc cuộn dải. Chưa đo.
4. **Chỉ Linux/Chrome:** khóa `fcntl` trong `main.py` và đăng ký native host chỉ cho `google-chrome` trên Linux; Windows/macOS chưa hỗ trợ. (Chỗ khảo sát này chạy từ Windows nhưng mã nằm ở máy Linux.)
5. **Khóa một instance** ở `main.py` có thể làm app thoát lặng lẽ (`return 0`) khi đã có instance chạy.
6. **Chỉ MangaDex, chỉ ID dạng UUID** (`ID`, `URL`, `asset_url`): link khác bị từ chối.
7. **Ngữ cảnh chỉ dùng được với OpenAI/Gemini:** translator khác bỏ qua ngầm ngoài thông báo trạng thái.
8. **Liên tục theo trang chỉ cho đích VIN:** các ngôn ngữ đích khác không có.
9. **Không có tạm dừng, không có tiếp tục sau crash cho dịch chương:** chưa đạt AC-10. Có bảng `chapter_memory_jobs` cho tác vụ bộ nhớ, nhưng chưa xác minh cho dịch.
10. **Chỉ một tác vụ dịch cùng lúc** (`start_library_translation` từ chối khi bận).
11. **Móc vào code upstream** (`app_logic.py`, `common.py`, `config.py`, `main_window.py`, `main.py`): xung đột khi đồng bộ upstream. Working tree còn thay đổi chưa commit.
12. **Chuỗi tiếng Việt cố định trong mã**, bỏ qua hệ thống i18n (`services/i18n_service.py`, `locales/`); locale `vi` không tồn tại.
13. **Phím tắt chữ cái đơn (A, D, F)** với ngữ cảnh `WidgetWithChildrenShortcut`: chưa xác minh có xung đột khi trỏ vào ô nhập.
14. **Sai lệch tài liệu:** `docs/work/STATUS.md` và `docs/product/REQUIREMENTS.md` đầu trang nói "chưa có app/chưa triển khai", trong khi `USER_FLOWS.md` mô tả prototype đã có. Cần đồng bộ theo `AGENTS.md`.
15. **Dữ liệu cục bộ nhạy cảm** (ảnh truyện, DB, API key trong `.env`): chưa kiểm tra `.gitignore` của `runtime/`. Cần đảm bảo `models`, `result`, `.venv` không vào Git.

## Checklist ưu tiên

1. [ ] Chạy `test/test_mangat_continuation.py` và các test upstream liên quan, ghi kết quả vào `STATUS.md` (việc này cần chạy code, ngoài phạm vi khảo sát chỉ đọc).
2. [ ] Viết test cho `mangat_store.py` (schema, `enqueue`, `order`, `asset_url`, `eligible_memory`) và `mangat_native.py` (kiểm tra origin, giới hạn kích thước).
3. [ ] Tách `Library` thành các phần nhỏ: catalog, reader, memory, job runner, để kiểm thử được.
4. [ ] Đồng bộ `STATUS.md`/`REQUIREMENTS.md` với hiện trạng prototype; ghi rõ FR nào đã có một phần.
5. [ ] Nối luồng file cục bộ (ảnh/thư mục/CBZ) vào thư viện và reader, đạt FR-01.
6. [ ] Thêm tạm dừng/tiếp tục và checkpoint bền vững cho dịch chương (FR-03, AC-10).
7. [ ] Thêm chỉ báo nguồn gốc ngôn ngữ và relay (FR-02, FR-12), không suy ra bản gốc từ bản dịch ngược.
8. [ ] Thêm chỉ báo vùng lỗi/fallback không chặn đọc (FR-14, AC-06, AC-07).
9. [ ] Thêm chế độ so sánh nguồn/bản dịch (FR-04) và cầu nối Reader↔Editor giữ vị trí và vùng chọn (AC-12).
10. [ ] Đưa chuỗi UI vào i18n, thêm locale `vi`.
11. [ ] Mở rộng hỗ trợ nền tảng (Windows/macOS, Chromium khác) cho native host.
12. [ ] Rà soát quy tắc Git cho `runtime/` về `models/`, `result/`, `.venv`, dữ liệu thư viện.
