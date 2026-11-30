# Luồng chapter continuation: khảo sát hiện trạng

Ngày khảo sát: 2026-11-30. Nhánh: `codex/chapter-continuation`. Phạm vi: chỉ đọc mã và tài liệu. Chưa chạy test, chưa gọi mạng hay model, không đọc `.env`, khóa API hay thư mục `.codex`/`.agents`/`.aws`.

Mọi đường dẫn `runtime/...` nằm trong checkout riêng `runtime/` (fork `manga-translator-ui`). Số dòng lấy từ lần đọc ngày 2026-11-30 và có thể lệch sau các commit mới.

**Giới hạn của bản khảo sát.** Tôi đã đọc toàn bộ `mangat_continuation.py`, `mangat_memory.py`, `mangat_store.py`, `test_mangat_continuation.py`, các đoạn liên quan của `ui/mangat_library.py`, `app_logic.py`, `manga_translator.py`, `translators/common.py`, `utils/batch_skip.py`, và tài liệu `STATUS.md`, `TEXT_RENDERING.md`, `EVALUATION.md`, `STORAGE.md`. Tôi chỉ dò bằng grep, chưa đọc kỹ: nội bộ `rendering/__init__.py`, `utils/path_manager.py`, `translators/gemini.py`/`openai.py`, `_start_translation_worker`, và phần cuối `mangat_library.py`. Chỗ nào dựa vào các phần này đều ghi «chưa xác minh».

## Mục tiêu

Mục tiêu đích: dịch trọn một chương Anh→Việt nhất quán với các chương trước. Cụ thể là:

- Giữ xưng hô theo hướng người nói → người nghe, giọng nhân vật, tên riêng và thuật ngữ.
- Không để nội dung chương sau, hoặc bản người dịch của chính chương đang dịch, lọt vào prompt.
- Dàn chữ thoại tự động đọc được, có fallback khi không vừa khung.

Nhánh hiện tại là một prototype Qt trong `runtime/`, chưa phải sản phẩm hoàn chỉnh. Hiện chưa có bằng chứng chạy trọn một chương với bộ nhớ lịch sử trên provider thật.

## Sơ đồ luồng

```text
[1] Nhập 2 link (extension Chrome -> native host com.mangat.library)
    enqueue('pair', en_id, {reference: vi_id})        -> SQLite: inbox
    MangaDex.pair(): cùng truyện, en/vi, cùng số chương
    tải ảnh -> ROOT/pages/<chapter>/<hash>/NNNN.ext   -> chapters.pages (JSON), edition_pairs
        |
[2] So sánh trang (UI: analyze_pair / pick_pair_pages)
    fingerprints 16x24 xám + cosine, ghép đơn điệu, tối đa 3 mốc
    Gemini xem 2 ảnh + OCR tiếng Việt của trang tham khảo -> notes
    quote (>=5 từ) phải nằm trong OCR  -> evidence image_ocr | image_candidate
                                                       -> SQLite: contrast_notes
        |
[3] OCR để rút ngữ cảnh (UI: analyze_reference)
    start_library_translation(reference=True, translator='none', save_text=True)
    -> ROOT/reference-ocr/<chapter>/ + sidecar JSON
    read_pages -> sample_pages (<=12 trang) -> batches (<=11000 ký tự)
    extract(): provider OpenAI/Gemini đã cấu hình -> parse_notes (kiểm quote)
                                                       -> SQLite: memory, memory_sources
        |
[4] Dựng ngữ cảnh (continuation_context) rồi chụp snapshot
    lọc work / target_language / số chương < chương hiện tại / cửa sổ 5 chương
    + contrast_notes image_ocr của chương liền trước (chỉ VIN)
    + fallback: research_examples (Qwen, chỉ đọc) khi danh sách rỗng
                                                       -> SQLite: continuation_snapshots
        |
[5] Dịch + render (UI: translate -> app_logic.start_library_translation)
    translator.mangat_context = context; mangat_page_continuity (VIN + gemini/openai)
    prompt: JSON ngữ cảnh + đoạn dặn xưng hô + lịch sử trang trước (context_size >= 2)
    OCR -> dịch -> inpaint -> dàn chữ -> PNG  -> ROOT/translations/<chapter>/<lang>/<snapshot_id>/
    sidecar JSON: translation, translation_pre_layout, mangat_page_context
                                                       -> SQLite: translations
        |
[6] Hàng đợi ghi nhớ sau render (UI: poll)
    đủ trang + translator là gemini/gemini_hq -> INSERT OR IGNORE chapter_memory_jobs
    poll_continuation chạy từng job: publish_chapter -> ask_gemini theo lô
    -> chapter_summaries (summary) + memory/memory_sources (luật có quote)
        |
[7] Đối chiếu bản người dịch
    chỉ qua [2]; ghi chú image_ocr của chương N chỉ được dùng cho chương > N
```

## Hiện trạng kèm đường dẫn

### Nơi lưu dữ liệu

`ROOT` = `$MANGAT_LIBRARY_DIR`, hoặc `$XDG_DATA_HOME/mangat`, hoặc `~/.local/share/mangat` (`runtime/desktop_qt_ui/mangat_store.py:13`).

| Dữ liệu | Nơi lưu | Ghi chú |
| --- | --- | --- |
| Hàng đợi nhập, truyện, chương, bộ nhớ, snapshot, tóm tắt, đối chiếu, preview, job ghi nhớ | SQLite `ROOT/library.sqlite3`, schema tạo trong `mangat_store.database()` (dòng 27) | Các bảng: `inbox`, `works`, `chapters`, `memory`, `memory_sources`, `translations`, `edition_pairs`, `continuation_snapshots`, `chapter_summaries`, `contrast_notes`, `reader_previews`, `chapter_memory_jobs` |
| Ảnh trang nguồn | `ROOT/pages/<chapter>/<hash>/NNNN.<ext>` | Đường dẫn lưu trong `chapters.pages` dạng JSON |
| Ảnh bìa | `ROOT/covers/<work>/` | |
| Bản dịch đã render | `ROOT/translations/<chapter>/<lang>/<snapshot_id>/` | Tên thư mục chính là id snapshot, cũng là `revision` của job ghi nhớ |
| OCR bản tham khảo | `ROOT/reference-ocr/<chapter>/` | Sidecar JSON do runtime ghi (`save_text=True`) |
| Sidecar từng trang | JSON cạnh bản dịch, qua `path_manager.get_json_path`/`find_json_path` | Vị trí chính xác chưa xác minh (chưa đọc `path_manager.py`) |
| Vị trí đọc gần nhất | QSettings `lastRead/<work>` | Không nằm trong SQLite |
| Kho nghiên cứu Qwen | SQLite ngoài, `$MANGAT_RAG_DB` hoặc `/run/media/<user>/MANGAT/canonical_rag_v2_vec.sqlite3` | Mở bằng URI `mode=ro` (`mangat_continuation.py:16-32`) |

### Từng bước

**[1] Nhận 2 link.**

- `enqueue` (`mangat_store.py:106`) chỉ chấp nhận kind `title|chapter|catalog|pair` và role `translate|reference`. Hai ID phải là UUID MangaDex và khác nhau.
- `MangaDex.pair` (`mangat_store.py:279`) yêu cầu cùng truyện, bản nguồn `en`, bản tham khảo `vi`, và cùng số chương (so bằng `Decimal`).
- Tải ảnh có giới hạn: host ảnh theo allowlist, 24 MB/ảnh, 32 MP, tối đa 500 trang.
- Nhập xong, UI tự mở chương (`mangat_library.py:568`).
- Hiện chỉ có cặp EN→VI. Link ngoài MangaDex bị từ chối.

**[2] So sánh trang** (`continuation.compare`, `mangat_continuation.py:216`).

- `match_pages` (dòng 159) dùng thumbnail xám 16x24, làm mờ, chuẩn hóa, rồi lấy cosine.
- Điều kiện nhận một cặp: ngưỡng ≥ 0.77, cách hạng hai ≥ 0.07, khớp hai chiều và đơn điệu.
- Tối đa 3 mốc; nếu nhiều hơn thì lấy ở vị trí 1/4, 1/2, 3/4.
- Không khớp được thì người dùng nhập tay, ví dụ `25:24, 26:25` (`pick_pair_pages`).
- Mỗi cặp gọi Gemini với 2 ảnh và OCR trang tiếng Việt (cắt 2400 ký tự).
  - Bắt buộc `same_scene == true`, tối đa 5 ghi chú.
  - Quote phải ≥ 5 từ. Quote nằm trong OCR thì gắn `image_ocr`, không thì `image_candidate`.
  - Ghi chú `address` phải có `→` và không chứa «speaker/unknown/người nói».
- OCR tiếng Việt lấy từ sidecar của bản tham khảo, thiếu thì đọc `dialogue_turns` từ kho nghiên cứu (chỉ đọc). Giả định khóa `chapter_id=<reference>` chưa xác minh.
- Kết quả lưu theo `revision` = sha256 của (trang, mốc), có cache.

**[3] Trích ngữ cảnh bằng OCR** (`ui/mangat_library.py:901-950`, `mangat_memory.py:176`).

- `ocr_reference` chạy runtime với translator `none` để lấy chữ OCR.
- `submit_reference` lấy mẫu ≤ 12 trang trải đều, chia lô ≤ 11000 ký tự, và gửi qua translator OpenAI/Gemini đã cấu hình (`SUPPORTED`).
- `parse_notes` giữ một ghi chú khi đủ các điều kiện sau:
  - `kind` thuộc `short|long|address|term|style`;
  - có số trang hợp lệ;
  - `quote` ≥ 5 ký tự và nằm trong văn bản trang sau khi chuẩn hóa;
  - độ dài trong giới hạn;
  - `address` có `→`.
- Tối đa 12 ghi chú mỗi lô.
- Nếu ngôn ngữ bản tham khảo khác ngôn ngữ đích (`same_language=False`) thì chỉ nhận `short|long`; `address|term|style` chỉ nhận khi cùng ngôn ngữ đích.
- `save_notes` ghi `memory` (với `known_from` = số chương, `target_language`) và `memory_sources` (release, trang, quote, provider, model). Có khử trùng lặp.

**[4] Dựng ngữ cảnh** (`continuation_context`, `mangat_continuation.py:74`).

- Điều kiện lọc: xem mục «Lọc ngôn ngữ và thứ tự thời gian» bên dưới.
- Mỗi mục trong `records` có `kind`, `subject`, `value`, `known_from`, `evidence_id`.
- `snapshot()` (dòng 136) ghi nguyên bản ngữ cảnh vào `continuation_snapshots` trước mỗi lần dịch, giúp kiểm tra lại sau này.

**[5] Dịch + render** (`mangat_library.translate`, dòng 882; `app_logic.start_library_translation`, dòng 1889).

- Gán `translator.mangat_context = context`, `extract_glossary=False`, `save_text=True`, `overwrite=False`, định dạng png.
- `mangat_page_continuity` bật khi không phải tham khảo, đích là `VIN` và translator thuộc `gemini|gemini_hq|openai|openai_hq`. Khi đó `context_size` tối thiểu là 2.
- UI báo «Translator này bỏ qua ngữ cảnh MangaT» nếu translator khác nhóm trên (dòng 892-898).
- `translators/common.py:1880-1909` đặt JSON ngữ cảnh ở đầu prompt người dùng, kèm lời dặn coi nó là dữ liệu, không phải chỉ thị. Đoạn «Vietnamese dialogue continuity» dặn:
  - theo dõi hai hướng xưng hô riêng;
  - tách thoại và lời dẫn;
  - không rút quy tắc từ số đông của cả trang;
  - mơ hồ thì dùng từ trung tính hoặc bỏ đại từ.
- `config.py:268-269` khai báo `mangat_context` và `mangat_page_continuity`.
- Lịch sử trang trước: `_build_prev_context` (`manga_translator.py:3086`) lấy `context_size` trang gần nhất có câu, dựng thành lượt hội thoại user/assistant. Sidecar lưu `mangat_page_context` (dòng 800-801). `translation_pre_layout` được ưu tiên, nên xuống dòng `[BR]` không làm bẩn ngữ cảnh. `_load_resume_pages` (`batch_skip.py:131`) nạp lại để chạy tiếp.

**[6] Hàng đợi ghi nhớ** (`ui/mangat_library.py:439-489, 526-552`; `mangat_continuation.py:325`).

- Sau khi render xong, nếu translator đang cấu hình là `gemini` hoặc `gemini_hq` và số trang đã ghi bằng số trang yêu cầu, UI thêm job vào `chapter_memory_jobs` (khóa `revision` = id snapshot, nên chạy lại không nhân đôi).
- `poll_continuation` chạy từng job một. Job thất bại có nút thử lại (`retry_memory`).
- `publish_chapter` bỏ qua nếu chương không có số hợp lệ hoặc đã có tóm tắt cùng `revision`.
- Với mỗi lô trang, `ask_gemini` trả `summary` (≤ 1100 ký tự mỗi lô) và `notes`. `short` bị bỏ, các loại còn lại qua `parse_notes`, rồi `save_notes` với provider `gemini`.
- Tóm tắt gộp ≤ 5000 ký tự, ghi vào `chapter_summaries` (khóa chính `(chapter, target)`).

**[7] Đối chiếu bản người dịch.**

- Chỉ có [2]. Ghi chú `image_ocr` của chương N được đưa vào ngữ cảnh của chương lớn hơn N dưới dạng `reference_example`: lấy chương liền trước có ghi chú, tối đa 6 mục, ưu tiên `address`.
- Còn có `preview()` (dòng 301): Gemini dịch thử một trang từ ảnh, lưu vào `reader_previews`. Đây là xem thử, không phải đường dịch chính.

**Tra cứu Qwen chỉ đọc** (`research_examples`, dòng 21).

- Chỉ chạy khi đích là `VIN`, file DB tồn tại và `records` rỗng. Vì vậy chỉ là gợi ý cold-start.
- Loại hẳn work hiện tại (`work_id NOT IN (work, 'mangadex:'+work)`).
- Lấy tối đa 384 ứng viên tiếng Việt, giới hạn `vec_rowid` 1..8192, tập đại từ và sắc thái cố định.
- «Seed» là một lượt thoại tiếng Anh có khớp từ khóa với tiêu đề hoặc mô tả truyện. Xếp hạng bằng tích vô hướng các vector 512 chiều đã lưu sẵn.
- Trả tối đa 6 nhãn `external_style_example` (sắc thái và cặp xưng hô). **Không nạp model Qwen, không mã hóa cảnh mới, không trả câu thoại.**

### Xử lý xưng hô, giọng, tên riêng, thuật ngữ

- Không có bảng nhân vật hay bảng bí danh riêng. Mọi thứ nằm trong `memory` dạng văn bản tự do với `kind`: `address` (subject «A → B»), `term`, `style`, `long`, `short`.
- Khử trùng lặp khi dựng ngữ cảnh: `address`/`term` trùng `(kind, subject)` thì giữ bản mới nhất (`ORDER BY id DESC`). Tối đa 18 bản ghi.
- Tên riêng và biến thể chính tả (ví dụ Schwartz/Schwarz trong `EVALUATION.md`) chưa có cơ chế bí danh chuẩn; chỉ trông vào ghi chú `term`.
- Chưa có mô hình cho xưng hô nhóm (một người nói với nhiều người nghe). `EVALUATION.md` ghi nhận `hai người` thay vì `hai em`.
- Việc xác định người nói/người nghe hoàn toàn do LLM suy luận từ văn bản và ngữ cảnh. OCR/layout chưa gán nhãn người nói. Chế độ ảnh (`is_image_mode` trong `common.py`) có tồn tại, nhưng đường thư viện có gửi ảnh cho translator hay không thì chưa xác minh.

### Dàn chữ thoại tự động và fallback

- Dùng lại pipeline của runtime: OCR → dịch → inpaint → render (`rendering/__init__.py`, `dispatch` ở dòng 2444, `resize_regions_to_font_size` ở dòng 1343).
- Các cơ chế đã thấy:
  - font tối thiểu `font_size_minimum` (dòng 929);
  - giảm cỡ chữ khi va chạm (`_shrink_font_for_layout_collisions`, dòng 973);
  - bố cục theo mặt nạ bóng thoại là tùy chọn, mặc định tắt (`balloon_fill_mask_layout`);
  - ngắt dòng bằng `[BR]` kèm phương án chèn đều theo ngân sách pixel (`auto_linebreak.py:938`).
- Thư mục `rendering/` chỉ thấy bộ ngắt dòng riêng cho tiếng Trung (`chinese_linebreak.py`). Chưa thấy bộ ngắt dòng riêng cho tiếng Việt (chưa xác minh kỹ).
- `EVALUATION.md` ghi nhận khi chạy thật: ngắt giữa âm tiết (`nê[BR]n`, `khô[BR]ng`) và một dòng dài tràn ngoài bóng thoại.
- Thang fallback trong `TEXT_RENDERING.md` (thẻ chú thích, bản rút gọn, giữ nguyên artwork) là thiết kế đề xuất. Chưa thấy trong mã một đường fallback tương đương cho vùng không dàn được; chỉ thấy các cơ chế co chữ và ngắt dòng ở trên.

### Lọc ngôn ngữ và thứ tự thời gian (chống spoiler)

Các lớp lọc đã có trong `continuation_context` và `eligible_memory` (`mangat_store.py:304`):

1. Đúng truyện: `memory.work` bằng work của chương hiện tại.
2. Đúng ngôn ngữ đích: `target_language IN ('', ngôn ngữ đích)`. Tóm tắt lọc theo `target`. `contrast_notes` chỉ dùng khi đích là `VIN`.
3. Thứ tự: `order()` đổi số chương sang `Decimal`; chuỗi không hợp lệ thành -1 và bị loại. Điều kiện là `0 <= known_from < số chương hiện tại` (nghiêm ngặt, nên chương hiện tại bị loại).
4. Luật toàn cục: bản ghi có `known_from=''` chỉ được qua nếu `kind` thuộc `term|style|address`. Chưa xác minh bản ghi này được tạo ở đâu (`save_notes` luôn gán số chương).
5. Cửa sổ 5 chương: lấy tối đa 5 số chương khác nhau, nhỏ hơn chương hiện tại, đang có trong bảng `chapters` của work. Không lấy chương cũ hơn để bù chỗ trống (có test).
6. Cặp ảnh: chỉ nhận `evidence == 'image_ocr'`, từ chương nhỏ hơn hiện tại, lấy một chương gần nhất, tối đa 6 mục.
7. Kho Qwen loại cùng work.
8. Trong cùng chương: ngữ cảnh trang chỉ lấy các trang đứng trước (`all_page_translations[:current_page_index]`). Nội dung cả lô vẫn nằm trong cùng một request; thiết kế cho phép (xem `EVALUATION.md`).

Ngôn ngữ bản tham khảo được ánh xạ qua `ISO_639_1_TO_VALID_LANGUAGES` và vài bí danh (`zh-hk`, `pt-br`, `es-la`) trong `extract` (`mangat_memory.py:176`).

## Đã xong

Mức bằng chứng ở cột cuối: **mã** = đã đọc mã; **test** = có unit test; **live** = có bằng chứng chạy thật trong tài liệu.

| Hạng mục | Bằng chứng |
| --- | --- |
| Nhập cặp EN–VI, kiểm tra cùng truyện/số chương, tải ảnh có giới hạn, hàng đợi `inbox` | mã. Tài liệu ghi một lần nhập live một release (31 trang) bằng handoff trình duyệt |
| Khớp trang bằng vân tay ảnh, chỉ giữ mốc chắc, cho chọn tay | mã. Pilot chương 63: 2 cặp trang |
| Đối chiếu Gemini 2 ảnh + OCR, kiểm quote, phân loại `image_ocr`/`image_candidate` | mã, test (với Gemini giả), live trong pilot chương 63 (9 ví dụ đã đối chiếu) |
| Trích ngữ cảnh từ OCR bản tham khảo, kiểm quote, khử trùng lặp, giới hạn lô | mã, test (OCR mẫu + provider giả) |
| Ngữ cảnh có lọc work/ngôn ngữ/thứ tự, cửa sổ 5 chương, short note bù khi thiếu tóm tắt | mã, test (`test_mangat_continuation.py`) |
| Snapshot ngữ cảnh trước mỗi lần dịch | mã, test |
| Truyền ngữ cảnh vào prompt dịch, đoạn dặn xưng hô có hướng, nhãn trang trong lô | mã, test (`NoneTranslator`) |
| Sidecar lưu `translation_pre_layout`, `mangat_page_context`, nạp lại khi chạy tiếp | mã, test |
| Hàng đợi ghi nhớ sau render (idempotent theo snapshot, thử lại job lỗi), `publish_chapter` chạy một lần | mã, test (Gemini giả) |
| Dịch thử một trang bằng Gemini xem ảnh | mã. Pilot chương 64 trang 6, chạy live 2 lần (có/không ngữ cảnh) |
| Chạy worker Qt trọn pipeline cho một trang (CPU, OCR, Gemini, inpaint, chữ Việt) | live một trang chương 64, khoảng 116 giây lần đầu |
| Chạy Qt worker 19/19 trang chương 11 với ngữ cảnh rỗng (136 vùng) | live, nhưng trước khi đổi sidecar |
| Tra cứu Qwen chỉ đọc kiểu cold-start | mã. Tài liệu ghi đã kiểm tra kho ở chế độ chỉ đọc. Không có test (test vá `research_examples` thành rỗng) |

Ghi chú: `docs/work/STATUS.md` đầu trang vẫn viết «không có app chạy được», trong khi mục «Next implementation step» mô tả prototype runtime. Hai đoạn này cần thống nhất khi cập nhật tài liệu.

## Chưa xong

**Chưa có bằng chứng chạy thật hoặc chưa được kiểm thử:**

- Chạy trọn một chương bằng provider thật *với* bộ nhớ lịch sử, rồi đo so với bản đối chứng. Lần chạy live có ngữ cảnh lịch sử gặp HTTP 429 (hết quota). Phần so sánh chương 11 dùng bản dịch phát lại thủ công (Codex), không phải đường dịch của app. Tài liệu tự nói nó không tách được ảnh hưởng của bộ nhớ.
- `publish_chapter` và vòng `chapter_memory_jobs` chạy live trên một chương hoàn chỉnh. Hiện chỉ có test với Gemini giả.
- `extract()` (trích ngữ cảnh qua translator thật) và `compare()` với ảnh thật không có test tự động. Mới có kiểm chứng tay trong pilot.
- Không có test cho `match_pages`, `start_library_translation`, `poll`, `MangaDex.pair` hay UI.

**Chưa làm:**

- Xưng hô nhóm, nhận diện người nói/người nghe từ hình, hồ sơ nhân vật có hướng và độ tin cậy.
- Bảng tên riêng/bí danh chuẩn (chính tả khác nhau giữa các bản).
- Cập nhật bộ nhớ cho đường OpenAI (job chỉ tạo khi translator là Gemini).
- Mã hóa câu truy vấn bằng Qwen, truy hồi toàn kho, truy hồi xa trong cùng truyện (đều ghi «proposed» trong `STORAGE.md`).
- Bộ ngắt dòng riêng cho tiếng Việt, kiểm tra tràn khung, và thang fallback (thẻ chú thích, bản rút gọn, giữ nguyên artwork SFX).
- Điểm chuẩn có chấm điểm: cùng translator và cài đặt cho hai điều kiện (có/không bộ nhớ), một chương dành riêng để xác nhận, không để chương tham khảo lọt vào prompt.
- Hỗ trợ cặp ngôn ngữ khác `en`→`vi`, và các nguồn khác ngoài MangaDex.

## Rủi ro chất lượng

1. **Vòng phản hồi lỗi từ chính bản dịch máy.** `publish_chapter` gọi `read_pages(..., include_translation=True)`, nên khối văn bản trang gồm cả nguyên văn và bản dịch máy (`→ ...`). `parse_notes` kiểm quote bằng cách tìm trong cả khối này. Một quote lấy từ *bản dịch máy* vẫn được nhận. Các luật `address`/`term`/`style` do đó có thể là lựa chọn sai của máy được lưu thành quy tắc cho chương sau. Giả thuyết này chưa được kiểm chứng bằng chạy thật.
2. **Không có kiểm tra con người cho bộ nhớ do máy sinh.** Chỉ có kiểm tra chuỗi. Không gắn nhãn người nói/người nghe từ ảnh. Luật `address` chỉ cần có `→`.
3. **Cửa sổ 5 chương chỉ áp dụng cho tóm tắt và short note.** Các luật `long|address|term|style` không bị giới hạn theo cửa sổ, chỉ bị chặn ở 18 bản ghi, và bản mới nhất (id lớn nhất) thắng. Mâu thuẫn giữa các chương không được xử lý ngoài quy tắc «mới hơn thắng». Dịch lại cùng một chương có thể sinh thêm bản ghi chồng lên bản cũ vì chỉ khử trùng lặp khi trùng khớp hoàn toàn.
4. **Thứ tự theo số chương, không theo thời gian truyện.** Số chương không hợp lệ bị bỏ. Chương phụ, đánh số lại theo phần, hoặc các nhóm dịch đánh số khác nhau có thể làm lệch ranh giới spoiler. Bản ghi `known_from=''` bỏ qua kiểm tra thời gian.
5. **Chỉ có ít mốc đối chiếu.** Tối đa 3 cặp trang mỗi lần so sánh, một chương liền trước được dùng. Theo `EVALUATION.md`, các ví dụ này chưa tái tạo được xưng hô cụ thể cho từng cặp nhân vật (Erich/Aegir; `ta/ngươi`). Việc OCR tiếng Việt đọc sai dấu hay số cũng làm hỏng quote.
6. **Gợi ý Qwen có độ liên quan thấp.** Seed là câu từ truyện khác khớp từ khóa, nhãn trả về chỉ gồm sắc thái và cặp đại từ. Dùng làm điểm khởi đầu thì được, không nên coi là bằng chứng về nhân vật.
7. **Translator ngoài nhóm OpenAI/Gemini bỏ qua toàn bộ ngữ cảnh.** UI có cảnh báo nhưng vẫn cho dịch.
8. **Chữ in ra.** Ngắt âm tiết, tràn bóng thoại, chữ nước ngoài còn sót khi OCR bỏ sót vùng. Không có bước kiểm tra sau render nào chặn lỗi này. Thang fallback chưa tồn tại.
9. **Chi phí và hạn mức.** Mỗi chương thêm vài lô gọi Gemini cho ghi nhớ, cộng với lần dịch. Đã gặp 429. Chưa có số liệu chi phí hay thời gian cả chương (trang đầu mất khoảng 116 giây, gồm tải model).
10. **Hardcode Gemini cho vòng ghi nhớ.** `ask_gemini` luôn dùng provider Gemini, kể cả khi người dùng chọn OpenAI để dịch. Mô hình tóm tắt có thể khác mô hình dịch, và điều kiện mở hàng đợi chỉ kiểm tra translator Gemini.

## Checklist ưu tiên

**P0: cần trước khi tin kết quả «nhất quán»**

- [ ] Sửa kiểm tra quote trong `publish_chapter`: chỉ so với văn bản nguồn (OCR gốc), không so với phần `→ bản dịch`. Thêm test cho trường hợp quote nằm trong bản dịch.
- [ ] Gắn nhãn nguồn gốc cho bộ nhớ (`human_reference` / `ocr_verified` / `machine_generated`). Với bộ nhớ máy sinh, chỉ đưa vào prompt khi có cờ rõ ràng hoặc ở mức độ tin cậy thấp hơn.
- [ ] Chạy chuẩn hóa một lần: một chương, cùng translator, cùng cài đặt, hai điều kiện (không bộ nhớ / bộ nhớ chỉ từ chương trước). Giữ bản tham khảo của chương đó ngoài prompt. Chấm xưng hô hai chiều, tên, thuật ngữ, độ đầy đủ, lỗi chữ riêng biệt.
- [ ] Chạy thử `publish_chapter` live trên một chương đủ trang, kiểm tra thủ công vài `memory` được sinh ra.

**P1: chất lượng và an toàn thời gian**

- [ ] Áp cửa sổ chương (hoặc điểm số theo độ gần) cho cả `long|address|term|style`. Quy định xử lý mâu thuẫn và phiên bản khi dịch lại cùng chương.
- [ ] Kiểm tra bản ghi `known_from=''` (ai tạo, ai duyệt). Ghi nguồn cho chúng.
- [ ] Thêm test cho `match_pages`, `compare` (ảnh tổng hợp), `extract` (provider giả), `start_library_translation` và hàng đợi `poll`.
- [ ] Cho đường OpenAI cũng tạo job ghi nhớ, hoặc ghi rõ trong UI rằng chỉ Gemini cập nhật bộ nhớ.
- [ ] Mô hình hóa xưng hô nhóm và bí danh tên riêng.
- [ ] Dùng ảnh để xác định người nói/người nghe cho các trang mơ hồ trước khi dịch (đã có thử nghiệm hai trang ở `EVALUATION.md`).

**P2: dàn chữ và mở rộng**

- [ ] Bộ ngắt dòng tiếng Việt theo âm tiết; kiểm tra tràn khung sau render; fallback có giới hạn theo `TEXT_RENDERING.md` (thẻ chú thích giữ nguyên artwork).
- [ ] Mã hóa truy vấn bằng Qwen và truy hồi xa trong cùng truyện, sau khi đã có đường cơ sở đo được.
- [ ] Số liệu thời gian và chi phí cả chương; xử lý hạn mức/429 có thể tiếp tục.
- [ ] Cập nhật `docs/work/STATUS.md` để thống nhất phần «không có app chạy được» với prototype `runtime/`, và ghi rõ phần nào là mock, phần nào là live.
