# Lưu trữ DB, embedding và RAG: bản đồ hiện trạng

Cập nhật: 2026-11-30. Tài liệu này ghi nhận kết quả kiểm tra chỉ đọc. Không có DB hay dữ liệu nào bị sửa. Không có nội dung truyện hay bản dịch nào được sao chép vào đây. Trạng thái: mô tả hiện trạng của prototype trong `runtime/`, không phải cam kết sản phẩm. Hợp đồng dữ liệu khái niệm nằm ở [data model](../../architecture/DATA_MODEL.md) và [storage](../../data/STORAGE.md).

## Mục tiêu

- Xác định DB nào thuộc app, DB nào chỉ phục vụ nghiên cứu, và quan hệ giữa chúng.
- Ghi lại model embedding, số bản ghi, schema, vị trí lưu và đường dẫn cấu hình để app tìm thấy dữ liệu.
- Đối chiếu kết luận "RAG làm thư viện ví dụ diễn đạt tiếng Việt" và các con số KW@5 với nguồn thật.
- Nêu việc cần làm để app dùng DB/embedding ổn định (cấu hình, kiểm tra tồn tại, di chuyển, sao lưu).

Phạm vi kiểm tra: schema và số dòng của các file SQLite mở ở chế độ chỉ đọc; liệt kê tên, loại và kích thước ở cấp thư mục trên ổ ngoài; đọc mã cấu hình đường dẫn trong `runtime/`. Không đọc `.env`, khóa, token, cookie hay thư mục `.codex`, `.agents`, `.aws`. Không gọi mạng.

Lượt kiểm tra bổ sung ngày 2026-11-30 (chỉ đọc, không chủ động ghi vào ổ `MANGAT`; riêng việc mở kho vector WAL bằng `mode=ro` làm đổi mtime của file `-shm`, xem mục «Volume, dung lượng và file lớn»): liệt kê `/mnt` và `/run/media`, `df -h`/`findmnt`, `du -h --max-depth=1` và `find` các file lớn trên ổ `MANGAT`, mở `library.sqlite3` mặc định và kho vector bằng `python3 -I` với URI `mode=ro`. Script đọc schema là file tạm ngoài repo (`/tmp/mangat_check/lib_schema.py`). Một số lệnh bị trình phân loại quyền tự động chặn tạm thời (thông báo `Stage 2 classifier error` hoặc `could not evaluate`); các lệnh đó được chạy lại nguyên văn và đã chạy được, không dùng cách vòng. `/run/media/root` trả về `Permission denied` và không được mở.

## Bản đồ dữ liệu

| # | Thành phần | Vị trí / cấu hình | Vai trò | Quy mô quan sát | Ngoài Git? |
| --- | --- | --- | --- | --- | --- |
| 1 | DB thư viện của app (`library.sqlite3`) | Thư mục gốc `ROOT` lấy từ `$MANGAT_LIBRARY_DIR`, nếu không có thì `$XDG_DATA_HOME/mangat`, nếu không nữa thì `~/.local/share/mangat` (`runtime/desktop_qt_ui/mangat_store.py`) | **Của app.** Thư viện chương, hộp thư trình duyệt, memory có nguồn, snapshot tiếp nối | **Đã kiểm 2026-11-30**: file có thật tại `~/.local/share/mangat/library.sqlite3` (167.936 byte, `journal_mode=delete`, `user_version=0`). `MANGAT_LIBRARY_DIR` và `XDG_DATA_HOME` đều trống trong shell kiểm tra nên `ROOT` là đường dẫn mặc định. Cùng thư mục có `app.lock` (0 byte), `covers/`, `pages/`, `translations/`. Số dòng ở mục «DB app ở `ROOT` mặc định» | Có: `*.sqlite3` bị `.gitignore` |
| 2 | Ba bản sao QA `qa-output/mangat-ch3-auto`, `mangat-ch11-auto`, `mangat-ch11-continuation` | Thư mục `qa-output/` trong repo | **Chỉ QA/thử nghiệm**, cùng schema với DB app | 118.784 đến 126.976 byte mỗi file; xem bảng bên dưới | Có: `/qa-output/` bị ignore |
| 3 | Kho vector nghiên cứu `canonical_rag_v2_vec.sqlite3` | Ổ ngoài `MANGAT` (exFAT) tại `/run/media/<user>/MANGAT/`; app tìm qua `$MANGAT_RAG_DB`, nếu không có thì đường dẫn mặc định này (`mangat_continuation.py`, `research_path`) | **Chỉ nghiên cứu**, app chỉ đọc (`mode=ro`) | 2.028.949.504 byte (khoảng 1,9 GiB, mtime 28/11 20:40), **đã xác nhận lại 30/11**; 594.598 vector 512 chiều (xác nhận qua `vec_turn_map` và `vec_turns_rowids`) | Có, nằm hoàn toàn ngoài repo |
| 4 | Kho đời trước `canonical_rag_v1.sqlite3.gz` | Cùng ổ | Lưu trữ cũ; app không tham chiếu | 13.328.482 byte (đã nén). Ghi chú 30/11: hai file `-shm` (32.768 byte) và `-wal` (0 byte) tìm thấy ở gốc ổ mang tên `canonical_rag_v2_vec.sqlite3-shm` và `-wal`, tức thuộc v2, không phải v1. Nhận định «thừa của v1» trong bản trước chưa được xác nhận và có thể là nhầm. Sự tồn tại của file `.gz` v1 chưa kiểm lại trong lượt này | Có |
| 5 | `-shm` / `-wal` của v2 | Cạnh file v2 | Dấu hiệu v2 đang ở chế độ WAL; `-shm` có mốc thời gian 2026-11-30 nên đã bị mở gần đây | 32.768 / 0 byte (đọc 30/11 trước khi mở DB: `-wal` mtime 29/11 20:26, `-shm` mtime 30/11 08:08) | Có |
| 6 | Dữ liệu nghiên cứu `MangaT-data/` | Ổ `MANGAT` | JSONL rà soát (vd. `vi-reconciled-agent-v3..v27`, `english-ai-approved-visual-v1..v3`, `ja-ai-approved-visual-v16`, `ja-visual-merged-v1`); các script còn trỏ tới `DATA-RESEARCH-004/assets/sha256` và `models/vietocr` trong thư mục này | Đo 30/11: **62 GB**, thư mục lớn nhất ổ. Mô tả «JSONL từ 28 KB đến 2,1 MB» của bản trước chỉ đúng với một số file: các `review.jsonl` của `vi-reconciled-agent-v18..v27` mỗi file khoảng 105 MiB. Còn có `canonical_rag_v2.sqlite3` (566 MiB, bản không vector), `DATA-RESEARCH-004/automation/state.sqlite3` (409 MiB), `DATA-RESEARCH-004/processing/state.sqlite3` (344 MiB), `models/manga-ocr-base/pytorch_model.bin` (424 MiB), `models/vietocr/vgg_transformer.pth` (145 MiB) | Có |
| 7 | `MangaT-local-double-check/` | Ổ `MANGAT` | Kết quả OCR kiểm tra chéo: `results/` và `sources/` (JSON theo mã sha256), `colab/` | Hàng trăm JSON nhỏ (1 đến 40 KB); tổng thư mục 4,2 GB (đo 30/11, trong đó `packages/torch/lib/libtorch_cpu.so` 413 MiB) | Có |
| 8 | `MangaT-box-check/`, `colab-shards/`, hai file `mangat-colab-results*.zip`, `OUTPUT_COLAB.txt` | Ổ `MANGAT` | Nhật ký chạy máy từ xa, gói shard Colab (`runtime.zip` 141.701.149 byte; 4 shard 75 đến 78 MB), nhật ký thử nghiệm | `OUTPUT_COLAB.txt` 40.211 byte. Đo 30/11: `MangaT-box-check/` 23 GB (có `runtime/research-004/normalization/state.sqlite3` 3.231 MiB và `runtime/data/live-pilot/processing/normalization/state.sqlite3` 575 MiB); `colab-shards/` 7,2 GB; `runtime.zip` 135,1 MiB, khớp 141.701.149 byte đã ghi | Có |
| 9 | `runtime/` | Repo, checkout riêng, hiện hiển thị là untracked | Mã nguồn app (Qt, tiện ích mở rộng Chrome, native host) | Không áp dụng | Chưa nằm trong lịch sử Git của repo này |
| 10 | `notebooks/` | Repo | Nơi lẽ ra chứa notebook xây vector | **Thư mục trống** | Không áp dụng |
| 11 | `/mnt`, `/media`, volume thứ hai dưới `/run/media/<user>/` | Hệ thống | Kiểm tra theo yêu cầu | **Đã kiểm 30/11 (mức liệt kê cấp một).** `/mnt` có `100gb` (rỗng, root), `d` (rỗng, root) và `D` (thuộc người dùng, có ACL; nội dung chưa liệt kê, chưa xác nhận có phải điểm gắn). `/run/media/root` bị `Permission denied`. `/run/media/<user>/` có đúng hai volume: `MANGAT` và `<volume-uuid>`. Volume thứ hai: `fuseblk` trên `/dev/sdb1`, 93,1 GB, dùng 29,4 GB, trống 63,7 GB. Các mục thấy ở gốc volume là thư mục chung (`steamapps`, `uiland_kits`, `test_symlink`...) và một thư mục `manga` chưa mở. Chưa quét sâu nên **chưa thấy dấu hiệu MangaT dùng volume này**, nhưng cũng chưa loại trừ. Chi tiết ở mục «Volume, dung lượng và file lớn» | Không áp dụng |

Ghi chú về ổ `MANGAT` (đã kiểm 30/11): gắn tại `/run/media/<user>/MANGAT`, thiết bị `/dev/sda1`, exFAT, tùy chọn `rw` (không phải chỉ đọc; `uid=1000`, `errors=remount-ro`), 119,2 GB, đã dùng 99 GB (84%), còn 20,2 GB (`df -h` làm tròn thành 120G/100G/21G). Cấp một của ổ chỉ có năm thư mục: `.Trash-1000`, `MangaT-box-check`, `MangaT-data`, `MangaT-local-double-check`, `colab-shards`. Các script nghiên cứu còn trỏ tới thư mục `tmp_gemini_sheets/` trên ổ, nhưng thư mục này **không có** trong danh sách cấp 1 hiện tại (đã bị xóa, di chuyển hoặc chưa tạo). Một số script khác còn mã cứng đường dẫn trên máy từ xa; đó là nhật ký nghiên cứu, không phải cấu hình app.

### Volume, dung lượng và file lớn (đo 2026-11-30, chỉ đọc)

| Volume | Thiết bị | Hệ tệp | Kích thước | Đã dùng | Trống | Liên quan MangaT |
| --- | --- | --- | ---: | ---: | ---: | --- |
| `/run/media/<user>/MANGAT` | `/dev/sda1` | exFAT, `rw` | 119,2 GB | 99 GB | 20,2 GB (84% đã dùng) | Có: kho vector, dữ liệu nghiên cứu |
| `/run/media/<user>/<volume-uuid>` | `/dev/sdb1` | `fuseblk` | 93,1 GB | 29,4 GB | 63,7 GB | Chưa thấy dấu hiệu (xem mục 11 của bản đồ) |
| `/` (ổ hệ thống) | `/dev/sdb3` | không ghi lại | 377 GB | 309 GB | 49 GB (87% đã dùng) | Có thể chứa DB app; chưa xác nhận `/home` không phải mount riêng |

Cấp một của ổ `MANGAT` (`du -h --max-depth=1`): `MangaT-data` 62 GB, `MangaT-box-check` 23 GB, `colab-shards` 7,2 GB, `MangaT-local-double-check` 4,2 GB, `.Trash-1000` 1,8 GB; tổng 99 GB, gồm cả các file nằm ngay ở gốc như kho vector.

File lớn nhất (đơn vị MiB, từ kích thước byte của `find`; không in nội dung):

| MiB | File |
| ---: | --- |
| 3.231,1 | `MangaT-box-check/runtime/research-004/normalization/state.sqlite3` |
| 1.935,0 | `canonical_rag_v2_vec.sqlite3` (gốc ổ) |
| 1.764,9 | `.Trash-1000/files/canonical_rag_v2_vec (1).sqlite3` (trong thùng rác) |
| 575,1 | `MangaT-box-check/runtime/data/live-pilot/processing/normalization/state.sqlite3` |
| 566,1 | `MangaT-data/canonical_rag_v2.sqlite3` |
| 423,6 | `MangaT-data/models/manga-ocr-base/pytorch_model.bin` |
| 413,1 | `MangaT-local-double-check/packages/torch/lib/libtorch_cpu.so` |
| 409,0 | `MangaT-data/DATA-RESEARCH-004/automation/state.sqlite3` |
| 344,1 | `MangaT-data/DATA-RESEARCH-004/processing/state.sqlite3` |
| 337,7 và 327,6 | hai file thô trong `MangaT-data/DATA-RESEARCH-003/raw/` |

Các file `canonical_rag_v2_vec*` ở gốc ổ: `.sqlite3` 2.028.949.504 byte (mtime 28/11 20:40), `-wal` 0 byte (29/11 20:26), `-shm` 32.768 byte (mtime 30/11 08:08 trước khi mở DB, **đổi thành 30/11 19:08 sau khi mở bằng `mode=ro`**). Lần mở chỉ đọc một DB ở chế độ WAL vẫn chạm vào file `-shm` (chỉ mtime đổi, kích thước vẫn 32.768 byte); `.sqlite3` (28/11 20:40) và `-wal` (0 byte, 29/11 20:26) không đổi. Đây là tác dụng phụ của SQLite, không phải sửa dữ liệu. Có thêm một bản kho vector khác kích thước (1.764,9 MiB) trong thùng rác của ổ; chưa so sánh nội dung hay băm với bản chính và không xóa.

### Quan hệ giữa các DB

- DB app (1, 2) và kho nghiên cứu (3) **độc lập**: khác file, khác schema, không có khóa ngoại. App chỉ nối chúng bằng chuỗi `work_id` (kho nghiên cứu có thể lưu dạng `mangadex:<uuid>` hoặc `<uuid>`; mã loại trừ cả hai dạng khi tìm ví dụ ngoài truyện).
- Kho (3) được xây từ dữ liệu OCR nghiên cứu trên ổ `MANGAT` (mục 6, 7). Chưa xác minh trong phiên này chuỗi xây dựng từng bước.
- Chuỗi v1 (4) là bản trước của v2 (3). Mối quan hệ chính xác về schema chưa được đối chiếu.
- Theo `AGENTS.md`, chỉ mục vector phải xây lại được; kho (3) hiện chưa thỏa điều này vì không thấy notebook/script xây trong repo.

### Ba DB QA (số dòng, không in nội dung)

| DB | chapters | memory | memory_sources | continuation_snapshots | works |
| --- | ---: | ---: | ---: | ---: | ---: |
| `mangat-ch3-auto` | 6 | 13 | 13 | 1 | 1 |
| `mangat-ch11-auto` | 11 | 49 | 49 | 1 | 1 |
| `mangat-ch11-continuation` | 11 | 23 | 23 | 2 | 1 |

Các bảng còn lại (`inbox`, `translations`, `chapter_memory_jobs`, `chapter_summaries`, `contrast_notes`, `edition_pairs`, `reader_previews`) đều có 0 dòng. `qa-output/mangat-ch11-blind-20261130` và `mangat-ch3-page-continuity` không chứa file SQLite (chỉ JSON). `memory_sources.quote` có thể chứa trích dẫn nguồn, nên các DB QA phải giữ ngoài Git.

### DB app ở `ROOT` mặc định (đo 2026-11-30, không in nội dung)

File `~/.local/share/mangat/library.sqlite3`: 167.936 byte, `user_version=0`, `journal_mode=delete`. Mở bằng `mode=ro`. Tìm `library.sqlite3` trong `~/.local/share` và repo cho ra bốn file: file này và ba bản QA đã nêu. Schema đọc ra có đủ 12 bảng như bảng schema bên dưới.

| Bảng | Số dòng | Bảng | Số dòng |
| --- | ---: | --- | ---: |
| `works` | 1 | `chapters` | 243 |
| `translations` | 1 | `inbox` | 3 |
| `continuation_snapshots` | 3 | `contrast_notes` | 1 |
| `edition_pairs` | 1 | `reader_previews` | 1 |
| `memory` | 0 | `memory_sources` | 0 |
| `chapter_memory_jobs` | 0 | `chapter_summaries` | 0 |

DB thật chưa có dòng `memory` nào, khác với ba bản QA (23 đến 49 dòng). Khóa ngoại và chỉ mục tự động khớp khai báo trong `mangat_store.py`; không đối chiếu thêm.

## Schema

### DB app (`library.sqlite3`)

`PRAGMA user_version = 0` trên cả ba bản QA: **chưa có phiên bản schema**. Bảng được tạo bằng `CREATE TABLE IF NOT EXISTS` trong `mangat_store.py`, có `PRAGMA foreign_keys=ON`.

| Bảng | Cột chính | Ghi chú |
| --- | --- | --- |
| `inbox` | id, kind, item, role, metadata, state (mặc định `pending`), error | `UNIQUE(kind,item,role)`; hộp thư từ tiện ích Chrome |
| `works` | id, title, cover, original_lang, description, updated | id là UUID MangaDex |
| `chapters` | id, work, volume, number, title, language, groups_text, pages, reference, resume | khóa ngoại `work` → `works` |
| `memory` | id, work, kind, subject, value, known_from, evidence, target_language, origin (mặc định `human_reference`) | khóa ngoại `work`; `known_from` phục vụ lọc theo biên niên |
| `memory_sources` | memory_id (PK, tham chiếu `memory.id`), release_id, page, quote, provider, model | quan hệ 1:1 với `memory` theo khai báo |
| `translations` | chapter, language, page, path | PK `(chapter, language, page)` |
| `continuation_snapshots` | id, chapter, target, context, created | ảnh chụp ngữ cảnh tiếp nối |
| `chapter_memory_jobs` | revision, chapter, target, paths, state | hàng đợi ghi nhớ |
| `chapter_summaries` | chapter, target, revision, summary | |
| `contrast_notes` | source, reference, revision, notes | |
| `edition_pairs` | source, reference | |
| `reader_previews` | run, page, model, lines | |

### Kho nghiên cứu (`canonical_rag_v2_vec.sqlite3`)

Lượt kiểm trước mở bằng `mode=ro&immutable=1`. Lượt kiểm 30/11 mở lại bằng `mode=ro` (không `immutable`) qua `python3 -I` và các số dưới đây **khớp**: `works` 3.167, `chapters` 6.619, `pages` 89.897, `dialogue_turns` 689.611, `vec_turn_map` 594.598, `vec_turns_rowids` 594.598, `vec_turns_chunks` 581, `vec_turns_vector_chunks00` 581, `vec_turns_info` 4. `journal_mode` đọc ra `wal`, `user_version=0`. Không đếm trực tiếp được `vec_turns` vì `sqlite3` của Python không nạp module `vec0` (`no such module: vec0`); số vector lấy từ `vec_turn_map` và `vec_turns_rowids`. Phân bố theo ngôn ngữ và nhãn `label_model` không chạy lại trong lượt này, giữ nguyên số của lượt trước.

| Bảng | Số dòng | Cột chính |
| --- | ---: | --- |
| `works` | 3.167 | work_id, title_json, aliases_json, tags_json, original_language, description |
| `chapters` | 6.619 | chapter_id, work_id, language, chapter_label, volume, page_count, turn_count, genre_setting, pronoun_pair, tone, label_model |
| `pages` | 89.897 | page_key, chapter_id, work_id, page_index, language, sha256, asset_path, width, height, source, turn_count, text, created_at |
| `dialogue_turns` | 689.611 | turn_id, work_id, chapter_id, page_index, turn_order, language, text, prev_turns_json, next_turns_json, bbox_json, is_noise, is_embeddable, page_key, source, char_len |
| `vec_turn_map` | 594.598 | vec_rowid, turn_id, work_id, chapter_id, language, genre_setting, pronoun_pair, tone |
| `vec_turns` (bảng ảo `vec0`) | n/a | `embedding float[512]` |
| `vec_turns_rowids` | 594.598 | rowid, id, chunk_id, chunk_offset |
| `vec_turns_chunks` | 581 | chunk_id, size, validity, rowids |
| `vec_turns_vector_chunks00` | 581 | rowid, vectors (BLOB) |
| `vec_turns_info` | 4 | key, value: chỉ ghi phiên bản sqlite-vec `v0.1.9` |

Chỉ mục: `idx_pages_chap`, `idx_turns_chap`, `idx_turns_lang`, `idx_turns_page`, `idx_vtm_filter(language, genre_setting, tone, pronoun_pair)`. `user_version = 0`.

Phân bố theo ngôn ngữ (đếm tổng hợp, không in văn bản):

| Ngôn ngữ | Chương | Lượt thoại | Lượt `is_embeddable` | Dòng trong `vec_turn_map` |
| --- | ---: | ---: | ---: | ---: |
| vi | 5.451 | 580.032 | 500.731 | 500.731 |
| en | 1.160 | 108.672 | 93.058 | 93.058 |
| ja | 8 | 907 | 809 | 809 |
| Tổng | 6.619 | 689.611 | 594.598 | 594.598 |

Số vector khớp chính xác số lượt `is_embeddable`. Nhãn `genre_setting`, `pronoun_pair`, `tone` ở cấp chương do LLM gắn: `label_model` có `flash_lite` (6.417), `gemini-flash-lite` (201), `gemini-3.5-flash-lite` (1). Đây là nhãn máy, chưa có duyệt của người. Số chunk 581 phù hợp với kích thước chunk 1.024 (580 chunk đầy cộng chunk cuối 678 vector); đây là suy ra từ số liệu, không phải khai báo trong DB. Dữ liệu vector chiếm khoảng 1,2 GB (594.598 × 512 × 4 byte) trên tổng 2,03 GB.

## Embedding/RAG

### Model và cấu hình

- Model: Qwen3-Embedding-0.6B, cắt còn 512 chiều rồi chuẩn hóa L2. Thông tin này lấy từ [storage](../../data/STORAGE.md), nơi ghi lại notebook xây dựng. **Bản thân DB không lưu tên model, độ cắt hay chuẩn hóa**; `vec_turns_info` chỉ có phiên bản sqlite-vec. Không thể tự kiểm chứng model từ file DB.
- Notebook xây vector không có trong repo (thư mục `notebooks/` trống), nên chưa tái lập được.
- Truy vấn: prototype **không mã hóa văn bản mới**. Nó đọc các vector đã lưu (BLOB `<f4`, reshape `(-1, 512)`) và xếp hạng bằng tích vô hướng.

### Cách app dùng kho nghiên cứu (`research_examples`)

- Chỉ chạy khi ngôn ngữ đích là tiếng Việt (`VIN`) và file kho tồn tại (`path.is_file()`).
- Lấy tối đa 384 ứng viên tiếng Việt (nhãn `pronoun_pair` thuộc bốn cặp xưng hô cố định, `tone` thuộc ba nhãn) và chỉ trong **8.192 vector đầu** (`vec_rowid BETWEEN 1 AND 8192`, khoảng 1,4% kho). Chưa xác minh 8.192 dòng đầu thuộc ngôn ngữ/tác phẩm nào.
- "Seed" là một lượt thoại tiếng Anh tìm bằng `LIKE` trên tối đa 12 từ lấy từ tiêu đề và mô tả tác phẩm; ứng viên được xếp theo độ giống với vector seed. Nếu không có seed hoặc ứng viên thì không xếp hạng.
- Đầu ra tối đa 6 mục, chỉ gồm **nhãn sắc thái và cặp xưng hô** kèm câu "Chỉ là ví dụ ngoài truyện". **Không trả câu văn tiếng Việt nào.**
- Mọi lỗi (`OSError`, `sqlite3.Error`, ...) bị nuốt và trả danh sách rỗng, không ghi log. Ổ chưa gắn, file bị khóa hay sai đường dẫn đều trông giống "không có ví dụ".
- Kho được mở bằng URI `mode=ro` (không `immutable`). Với DB đang ở chế độ WAL trên exFAT, việc mở có thể cần file `-shm`; ổ hiện gắn `rw` (xem trên); hành vi khi ổ gắn chỉ đọc vẫn chưa kiểm tra.
- Bước tra cứu bản phát hành/trang để đối chiếu trích dẫn cũng mở kho chỉ đọc (`mangat_continuation.py`, dòng khoảng 243). Chưa đọc kỹ phần này nên chưa mô tả phép nối.

### Đối chiếu với kết luận

**"RAG làm thư viện ví dụ diễn đạt tiếng Việt"**: kho có dữ liệu phù hợp (500.731 lượt thoại tiếng Việt đã nhúng, nhãn sắc thái và xưng hô), nhưng code hiện chỉ dùng nhãn, không đưa ví dụ diễn đạt (câu văn) vào prompt. Kết luận đúng như *hướng thiết kế đề xuất*, chưa là hành vi đã triển khai. Cần quyết định về bản quyền khi đưa câu văn nghiên cứu vào prompt hoặc gói phân phối.

**Số liệu KW@5**: **chưa có nguồn trong repo** (không có trong `docs/`, `qa-output/`, `scripts/`, `notebooks/`). Các con số có xuất hiện trong nhật ký `OUTPUT_COLAB.txt` nằm trên ổ `MANGAT`, ngoài Git:

| Phép đo trong nhật ký | KW@5 | Ghi chú |
| --- | --- | --- |
| Part A, tổng, một series (mã rút gọn `20a93e77`) | 53/90 = **58,9%** | SeriesHit@5 68/90 = 75,6% |
| Part A, `series_proper_noun` (tên riêng) | 20/30 = 66,7% | SeriesHit@5 29/30 |
| Part A, `series_combat` | 21/30 = 70,0% | |
| Part A, `series_vulgar` | 12/30 = 40,0% | |
| Part B (VI, liên kho), tổng | 41/90 = 45,6% | |
| Part B, `culture_ritual` | 25/45 = 55,6% | |
| Part B, `vulgar_slang` | 16/45 = **35,6%** | |
| Part C (EN), tổng | 22/60 = 36,7% | `en_culture_ritual` 40,0%; `en_vulgar_slang` 33,3% |

Lưu ý khi dùng các số này:

- **58,9% là tổng Part A**, không riêng cho tên riêng. Điểm tên riêng trong cùng nhật ký là 66,7%. Cách diễn đạt "điểm yếu tên riêng KW@5 58,9%" cần sửa lại.
- **35,6% đúng là `vulgar_slang` của Part B** (tiếng Việt, liên kho).
- Mỗi nhóm chỉ 30 đến 45 truy vấn, nên sai số lớn. Định nghĩa KW@5 (giả định: từ khóa kỳ vọng xuất hiện trong top 5) và bộ truy vấn chưa được đọc/xác minh trong phiên này.
- Nhật ký không có script hay notebook đi kèm trong repo, nên chưa tái lập được. Theo `AGENTS.md`, đây chỉ là kết quả khám phá ngoài repo, không được ghi như benchmark đã triển khai hay kết quả đã kiểm chứng.

## Khoảng trống

| Mức | Khoảng trống | Hệ quả |
| --- | --- | --- |
| Cao | Kho vector nằm trên ổ ngoài exFAT và đường dẫn mặc định mã cứng theo `/run/media/<user>/MANGAT/` | Đổi máy, đổi nhãn ổ hay chưa gắn ổ thì RAG tắt âm thầm |
| Cao | Lỗi mở kho bị nuốt, không log, không báo UI | Không phân biệt được "ổ vắng" với "không có kết quả" |
| Cao | Không có notebook/script xây vector trong repo; DB không ghi model, độ cắt, chuẩn hóa | Không tái lập được; vi phạm nguyên tắc chỉ mục xây lại được; rủi ro trộn không gian vector |
| Cao | Số KW@5 chỉ có trong nhật ký ngoài Git, không có bộ truy vấn, không script | Không dùng được làm căn cứ quyết định; dễ trích sai (đã thấy nhầm nhãn 58,9%) |
| Trung bình | `user_version = 0` ở cả DB app và kho; không có cơ chế migration | Thay đổi schema khó kiểm soát |
| Trung bình | `$MANGAT_RAG_DB` và `$MANGAT_LIBRARY_DIR` chỉ được mô tả trong `docs/work/areas/`, không có trong tài liệu chính hay `.env.example` | Người dùng mới khó biết cách cấu hình |
| Trung bình | Kho ở chế độ WAL trên exFAT; còn `-shm`/`-wal` mồ côi của v1 | Dễ hỏng khi tháo ổ không an toàn; chưa kiểm tra hành vi chỉ đọc |
| Trung bình | Mã chỉ dùng 8.192 vector đầu và chỉ trả nhãn | RAG hiện chưa đúng nghĩa "thư viện ví dụ diễn đạt" |
| Thấp | Chưa có chính sách sao lưu cho DB app và kho; `tmp_gemini_sheets/` mà script tham chiếu không còn ở gốc ổ | Script nghiên cứu cũ không chạy lại được |
| Trung bình | Dư thừa trên ổ `MANGAT` (còn 20,2 GB, 84% đã dùng): bản kho vector thứ hai trong thùng rác (1.764,9 MiB), `MangaT-data/canonical_rag_v2.sqlite3` (566 MiB), nhiều `review.jsonl` khoảng 105 MiB mỗi phiên bản | Tốn khoảng vài GB; chưa so sánh nội dung hay băm, không xóa gì |
| Đã kiểm 30/11 | Dung lượng thư mục, `/mnt`, volume thứ hai, DB app ở `ROOT` mặc định | Xem các mục «Volume, dung lượng và file lớn» và «DB app ở `ROOT` mặc định». Còn chưa kiểm: nội dung `/mnt/D`, quét volume thứ hai tìm dấu vết MangaT, `/run/media/root` (`Permission denied`), chuỗi xây vector, ngôn ngữ của 8.192 vector đầu |

## Checklist

Hai mục cuối về đo dung lượng và kiểm tra `ROOT`/`/mnt`/volume thứ hai đã được làm một phần ngày 2026-11-30 (đánh dấu `[x]`); các mục còn lại là đề xuất cho các bước tiếp theo.

- [ ] Chốt một biến cấu hình cho kho nghiên cứu (`MANGAT_RAG_DB`) và ghi vào tài liệu chính và `.env.example` (chỉ tên biến, không giá trị riêng tư). Bổ sung `MANGAT_LIBRARY_DIR` tương tự.
- [ ] Thêm kiểm tra khi khởi động: file tồn tại, mở được ở chế độ chỉ đọc, có đủ bảng/cột, số vector bằng số dòng `vec_turn_map`, chiều vector là 512. Hiển thị trạng thái "RAG: tắt (lý do)" thay vì trả rỗng âm thầm và ghi log lý do.
- [ ] Ghi metadata cấu hình embedding cùng kho (model, độ cắt 512, chuẩn hóa L2, phiên bản xây, ngày, mã băm nguồn), ví dụ một bảng `build_info` hoặc file manifest cạnh DB. Từ chối dùng khi cấu hình không khớp.
- [ ] Đưa notebook/script xây vector vào repo (hoặc ghi rõ vị trí), không kèm khóa, để kho xây lại được.
- [ ] Di chuyển kho sang vị trí cục bộ ổn định của máy (ví dụ thư mục dữ liệu app) hoặc coi ổ ngoài là bản lưu trữ. Ổ hệ thống còn khoảng 49 GB (đo 30/11) nên đủ chỗ cho bản sao 1,9 GiB; ổ `MANGAT` còn khoảng 20 GB. Khi sao chép, tính sha256 trước và sau, và dọn `-shm`/`-wal` mồ côi sau khi xác nhận.
- [ ] Đặt kho ở chế độ đọc tĩnh: sau khi sao chép, chuyển chế độ journal về `DELETE` trên **bản sao** và mở bằng `immutable=1`, để không phụ thuộc file `-shm`/`-wal`. Không thao tác trên bản gốc.
- [ ] Sao lưu: DB app và `memory_sources` trước mỗi lần chạy lớn; kho nghiên cứu một bản nén kèm sha256 (như `v1.gz`); ghi lịch và nơi lưu ngoài Git.
- [ ] Đặt `PRAGMA user_version` và một cơ chế migration tối thiểu cho DB app trước khi phát hành.
- [x] Đo dung lượng từng thư mục trên ổ `MANGAT` (xong 30/11, `du` chạy nền; kết quả ở mục «Volume, dung lượng và file lớn»).
- [ ] Xác định số phận của `tmp_gemini_sheets/` (không có ở cấp một của ổ).
- [x] Kiểm tra DB app ở `ROOT` mặc định, `/mnt` và volume thứ hai ở mức liệt kê cấp một (xong 30/11).
- [ ] Xác nhận tiện ích Chrome cùng app dùng chung một `ROOT`; liệt kê `/mnt/D` và quét volume thứ hai tìm dấu vết MangaT.
- [ ] Đưa bộ truy vấn và script đo KW@5 vào repo (hoặc ghi vị trí), định nghĩa KW@5, tăng số truy vấn mỗi nhóm; chỉ khi đó mới cập nhật [Evaluation](../../quality/EVALUATION.md). Cho đến lúc đó ghi "chưa có nguồn trong repo".
- [ ] Quyết định (và ghi vào [decision register](../../decisions/DECISIONS.md)) việc có đưa câu văn tiếng Việt từ kho nghiên cứu vào prompt hay chỉ dùng nhãn, và bỏ giới hạn 8.192 vector đầu nếu giữ RAG.
