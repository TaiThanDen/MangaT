# Khảo sát dữ liệu nghiên cứu và công cụ trong `scripts/`

Ngày khảo sát: 2026-11-30. Phạm vi: chỉ đọc tài liệu và tên/đầu file/kích thước script; không chạy script thu thập, OCR hay unit test, không gọi mạng, không đọc `.env*`, khóa API, `.codex`, `.agents`, `.aws`. Chỉ có `scripts/check_docs.py` được chạy. Đây là báo cáo khảo sát của agent, không phải quyết định sản phẩm; trạng thái yêu cầu/đề xuất vẫn do [decision register](../../decisions/DECISIONS.md) sở hữu.

Giới hạn của chính báo cáo này: phân loại script dựa trên tên, header, số dòng, ngày sửa, `git status`, và mức độ được nhắc trong `PROCESSING.md`/`COLLECTION.md`/`STATUS.md`. Tôi chưa đọc thân của phần lớn script, chưa xác nhận số tham chiếu chéo giữa các script, và không thể thấy dữ liệu trên ổ `MangaT-data` nên không kiểm tra được số liệu so với artifact thật.

## Mục tiêu

1. Tóm tắt DATA-RESEARCH-001..006: đã thu được gì, chất lượng ở mức nào, phần nào còn "chưa đánh giá".
2. Phân loại các script: còn dùng, một lần, trùng lặp, nên gom/dọn.
3. Ghi kết quả `check_docs.py`.
4. Đề xuất cách nối dữ liệu/công cụ vào app (gói tri thức, benchmark) và danh sách việc cần làm.

## Tóm tắt từng đợt

Mức chất lượng dùng thang của [QUALITY.md](../../data/QUALITY.md): L2 = tải/parse/hash/decode; L3 = có cấu trúc, provenance, ứng viên; L4 = đánh giá nghĩa song ngữ; L5 = pack được duyệt. Không đợt nào vượt L3 có giới hạn. Mọi bản ghi đều `human_approved=false`; dữ liệu nằm ngoài Git trên ổ `MangaT-data`, Git chỉ giữ báo cáo, catalog metadata, schema.

| Đợt | Đã thu được (số liệu theo báo cáo) | Chất lượng đã kiểm | Còn "chưa đánh giá" |
| --- | --- | --- | --- |
| [001](../../data/RESEARCH-001.md) — staging từ điển/corpus, ngày 2026-11-17 | 471 bản ghi chuẩn hóa từ 9 nguồn (JMdict_e 219.135 entry, CC-CEDICT 125.423, Tatoeba Hàn, OPUS ja/ko/cmn–vi, UD Korean GSD, Wikidata, Aozora); 24 file tải + 5 file enrichment (29 file, ~19,9 MiB); catalog 13 ứng viên. Bổ sung: kiểm alignment 2.223 cặp, sửa 132 bản ghi cặp mẫu; 31/32 cặp Hàn–Việt khớp exact ID/text/contributor hai phía | L2 đầy đủ: SHA-256 24→29 file, parse toàn bộ, 471 bản ghi qua JSON Schema 2020-12. Mẫu từ điển lấy đầu tập nên không đại diện ngẫu nhiên | Nghĩa/fidelity mọi cặp song ngữ; hướng dịch gốc; ja–vi 1:n (75 segment không phải 1:1); 1 dòng ja–vi thiếu chữ Latin; MangaDex bị reset lúc đó (sau đó đã khắc phục ở 003/004); KRDICT chưa có key; FLORES loại khỏi RAG/TM |
| [002](../../data/RESEARCH-002.md) — Pepper&Carrot, 2026-11-17 | Tập 1–6, 31 edition, 47 vị trí trang logic (35 trang nội dung), 113 asset ảnh, 1.926 vùng chữ SVG, 1.333 đoạn transcript, 2.958 alignment ứng viên → 1.124 sau sàng lọc; bộ nhớ 51 mục, 7 tên/vai, 20 thuật ngữ, 25 sự kiện, 6 xưng hô; 490 file/78,5 MB | L2 + L3 có giới hạn: parse SVG/JSON, hash 490 file, decode 113 asset, schema 9 loại JSONL, original language tách theo tập (en tập 1–5, fr tập 6) | 1.124 cặp `reference_eligible=false`, chưa duyệt nghĩa; không OCR/render/benchmark; bbox SVG chưa đăng ký với ảnh render; chỉ là webcomic phương Tây bổ trợ (đã tạm dừng làm hướng chính) |
| [003](../../data/RESEARCH-003.md) — Manga Nhật thực tế, partial | Shortlist 25 tác phẩm (24 chỉ là metadata Jump+, 1 tải thật: *Black Jack ni Yoroshiku*, 7 chương, 194 trang độc lập/209 trang PDF); 40/40 trang xem kỹ layout; 22 vùng chữ nháp, 55 mục memory, 12 nhóm dịch nháp Nhật→Việt; probe MangaDex: `/ping` 200 + 3 metadata | L2 cho PDF/ảnh (CRC, hash, decode, 0 text layer nên cần OCR); L3 mức nháp có evidence và chronology | Chưa hoàn thành pilot ba tác phẩm; 0 edition dịch độc lập (`reference_edition_id=null`); 12 nhóm dịch là bản agent tự dịch, không phải cặp tham chiếu; chưa có OCR engine/benchmark; Jump+ 0 ảnh (điều khoản); Manga109-s chưa dùng |
| [004](../../data/RESEARCH-004.md) — catalog MangaDex 111 ứng viên, partial | Catalog 111 provider work ID (truy vấn có giới hạn), 107 cụm ứng viên, 3.286 release ID; 90 feed có release, 21 feed rỗng; kế hoạch mẫu 90 bộ/198 release/13 ngôn ngữ; 119 file ảnh/112 MB. Sau đổi mạng: 5 tác phẩm mẫu/10 release (3 Nhật, 5 Anh, 2 Việt), 197 page ID; pool tự động 6.223 ứng viên Việt (safe/suggestive) là số ứng viên, không phải số đã tải | L2 cho ảnh đã tải (hash, decode); xem trang 4 ảnh, 2 tương ứng trang xác nhận bằng mắt, 2 vùng thoại ứng viên | 0 cặp thẩm định nghĩa; chưa xác minh 111 = 111 truyện độc lập; ngôn ngữ nguyên tác là khai báo metadata; 89/90 bộ chưa tải đủ mẫu; snapshot bảng là lịch sử trước khi thử lại, tiến độ hiện tại nằm trong `automation/status.json` (không đọc được từ đây) |
| [005](../../data/RESEARCH-005.md) — tham chiếu Nhật–Anh–Việt, 2026-11-18 | 19 file tải/38,58 MB: OEWN 2025 (135.969 entry, 107.519 synset), JMnedict (743.690), KANJIDIC2 (13.108 ký tự), Tatoeba en–vi (9.846 cặp)/en–ja (220.271), 2 snapshot AJKF, annotation công khai Manga109 (61.465 onomatopoeia, 132.692 liên kết speaker–text; không có ảnh); kiểm kê lại 001/002 (hash khớp 511 mục Pepper&Carrot); 403 mẫu chuẩn hóa | L2: SHA-256, parse gzip/XML, CRC ZIP; số dòng hai phía bằng nhau | Chỉ screened cấu trúc; en–ja có 470 lượt cặp trùng exact (gắn cờ, chưa làm sạch); Nichibunken 403; Manga109 TLS/DNS lỗi nên 0 ảnh; AJKF chưa rõ quyền đóng gói; chưa có ví dụ văn học Nhật–Anh–Việt đã thẩm định |
| [006](../../data/RESEARCH-006.md) — từ điển Anh–Việt và Nhật–Việt | Kaikki/Wiktionary tiếng Việt: Anh 133.547 bản ghi/119.291 đầu mục/190.917 nghĩa; Nhật 12.479/11.859/13.612; 8 file/135,4 MB | L2: toàn bộ JSONL parse, SHA-256 8 file, đọc mẫu love/promise/brother/you và 辞書/ありがとう/私/愛 bằng agent | Nhật–Việt có 3.622 nghĩa không gloss, 4.704 bản ghi tên riêng, 2.004 romanization; chỉ ~1.728 đầu mục có gloss sau khi bỏ tên riêng/romanization nên là bộ tham chiếu hạn chế; URL Kaikki "postprocessed" bị đánh dấu deprecated; CC BY-SA 4.0 cần attribution; xưng hô chưa chọn theo ngữ cảnh |

Hai công cụ đi kèm đợt 004: [collector](../../data/COLLECTION.md) (đã có smoke thật: pilot 5 tác phẩm hoàn tất, chạy tự động 40 worker, tiến độ toàn bộ chưa khẳng định) và [processor](../../data/PROCESSING.md) (smoke 48 ảnh không lỗi job nhưng sai dấu tiếng Việt dù điểm cao; 49 ứng viên khớp trang EN/VI, 1 cái xác nhận bằng mắt; Gemma queue đo thông lượng ~1.761 đọc/phút ở 40 worker, không đánh giá độ chính xác).

### Điểm lệch cần để ý giữa tài liệu và quy tắc

- `AGENTS.md` coi AI-approved là mức nền chuẩn và không bắt buộc `human_approved`; các báo cáo nghiên cứu đều ghi `human_approved=false`/"không có phê duyệt". Cần một trạng thái `ai_approved` riêng trong schema nghiên cứu, nếu không thì mọi dữ liệu mãi ở "chưa duyệt".
- `docs/README.md` ghi "Updated: 2026-11-18" trong khi `STATUS.md` là 2026-11-30.
- `RESEARCH-004.md` còn nhắc tên mount cục bộ và nhãn ổ cứng trong tài liệu công khai; mức rủi ro thấp nhưng trái nguyên tắc "không đưa đường dẫn riêng vào tài liệu công khai".
- Số 111 (004), 6.223 (collector) và các số tiến độ tự động thuộc ba ledger khác nhau; STATUS đã tách nhưng người đọc dễ cộng nhầm.

## Bảng phân loại script

Toàn bộ `scripts/` trừ `check_docs.py` đều **chưa được Git theo dõi** (`??`); `git ls-files scripts` chỉ có 1 file. Tổng ~10.000 dòng Python. 10 file test (929 dòng) trong `scripts/tests/`, chưa chạy trong phiên này.

| Nhóm | File | Phân loại | Ghi chú |
| --- | --- | --- | --- |
| Hạ tầng thu thập | `collect_mangadex.py` (1003 dòng), `plan_manga_sample.py`, `plan_manga_bridge.py`, `report_direct_coverage.py`, `requirements-data-research.txt` | **Còn dùng (lõi)** | Có tài liệu COLLECTION.md; chỉ `collect_mangadex` có test (299 dòng). Planner/report chưa test. Không phải connector app |
| Hạ tầng xử lý | `process_mangadex.py` (551), `requirements-data-processing.txt` | **Còn dùng (lõi)** | Có PROCESSING.md và test (175 dòng) |
| Kiểm tài liệu | `check_docs.py` | **Còn dùng (lõi)** | Chạy được, xem phần kết quả |
| OCR hạng nhì Việt | `refine_vietnamese_ocr.py`, `reread_vietnamese_drafts.py`, `reconcile_vietnamese_ocr.py`, `audit_vietnamese_ocr.py`, `merge_vietnamese_visual_reviews.py` | **Còn dùng, thử nghiệm** | Chuỗi triage tiếng Việt có tài liệu; test chỉ cho `refine_*` và `merge_*`. `reread`/`reconcile`/`audit` chưa test |
| OCR hạng nhì Anh | `repair_english_ocr.py`, `audit_english_images.py`, `compare_english_image_ocr.py`, `merge_english_visual_reviews.py` | **Còn dùng, thử nghiệm** | Chỉ `merge_*` có test; phần sửa chính tả dựa wordlist + Tatoeba chưa test |
| OCR hạng nhì Nhật | `audit_japanese_ocr.py`, `reread_japanese_regions.py`, `merge_japanese_visual_reviews.py`, `audit_ocr_overlap.py` | **Còn dùng, thử nghiệm** | `audit_ocr_overlap` và `merge_japanese_*` có test; mô hình Manga OCR chưa được ghi là đã kiểm |
| Mô hình ngôn ngữ | `refine_language_models.py`, `double_check_ocr.py` | **Còn dùng nhưng chồng chéo** | Cùng mục đích "ý kiến thứ hai VietOCR/Manga OCR" trên vùng đã phát hiện; `double_check_ocr` là phiên bản đa-ledger, có checkpoint. Cân nhắc gộp hoặc ghi `refine_language_models` là bản tiền thân. Không có test |
| Chuyển tải OCR phân tán | `ocr_local_bridge.py`, `ocr_local_worker.py` | **Còn dùng có điều kiện** | Gắn với run Boxes; không test |
| Chuyển tải Colab | `ocr_colab_bridge.py`, `ocr_colab_batch.py` (thủ công), `ocr_colab_drive.py` (Drive), `ocr_colab_pack.py` + `ocr_colab_director.py` (shard), `ocr_colab_launch.py`, `ocr_colab_runtime.py` | **Trùng lặp một phần, đang nằm yên** | Ba cách chuyển (ZIP thủ công, mailbox Drive, shard) cho cùng bài toán; PROCESSING.md ghi 49.744 job đã trả về `pending` ngày 2026-11-19 để chạy qua đêm trên Boxes, nên nhánh Colab hiện dormant. Không test; số đo Colab là baseline của runtime cũ |
| Vision qua gateway | `respan_image_read.py` (1 ảnh, có test), `respan_vision.py` (batch resume, có test), `gemma_scan_supervisor.py` (có test) | **Còn dùng; trùng lặp một phần** | `respan_vision` là phiên bản batch tổng quát hơn `respan_image_read`; nên giữ một CLI, hoặc để cái cũ làm wrapper. Dịch vụ trả phí/có thể giữ ảnh trong log; chọn nhà cung cấp cần user cho phép |
| Benchmark thô | `run_eval.py` | **Cần dọn/tái cấu trúc** | Không được tài liệu nào nhắc, không test; đường dẫn tuyệt đối cứng tới dataset `benchmark-30` trên máy Boxes và hai model hard-code; tự nạp thông tin xác thực từ file cục bộ kiểu env (tôi không đọc nội dung). Đo bằng độ giống chuỗi (`difflib`), không phải CER/WER. Kết quả không được ghi trong STATUS/EVALUATION nên **không được trích như benchmark** |
| Một lần: xử lý theo batch | `process_batch_0014.py`, `process_batch_0026.py`, `process_batch_13.py`, `process_batch_0444.py`, `process_all_0439.py`, `process_batch_0439.py`, `process_batch_0458_clean.py`, `process_batch_0466.py`, `process_batch_1318.py` | **Một lần — nên lưu trữ/xóa khỏi `scripts/`** | Tạo 2026-11-27 16:09–16:30; tên gắn số batch cụ thể; header là ghi chú "let's clean each page" (quy tắc làm sạch viết tay theo trang). Không có trong tài liệu nào tôi đọc |
| Một lần: làm sạch/sinh kết quả | `clean_0458_full.py`, `clean_batch_1324.py`, `clean_batch_0466_thorough.py`, `generate_result_0439.py`, `generate_result_1318.py` | **Một lần** | Cùng đợt 11-27; `clean_*`/`generate_result_1318` là 21–31 KB mã chứa nhiều ánh xạ theo trang |
| Một lần: dump/kiểm | `dump_0458.py`, `dump_1318.py`, `inspect_1318.py`, `verify_1318.py` | **Một lần (10–11 dòng)** | Script kiểm nhanh cho từng batch |
| Dữ liệu lẫn trong `scripts/` | `cleaned_0458_result.json` (31 KB), `cleaned_batch_0439.json` (23 KB) | **Nên chuyển ra ngoài repo** | File dữ liệu, đang untracked trong thư mục mã. Tôi chưa mở nội dung; nếu chứa văn bản truyện/bản dịch thì trái nguyên tắc không đưa bản dịch tải về vào Git |

Mẫu số tham chiếu: nhóm "Một lần" và `run_eval.py` không xuất hiện trong `PROCESSING.md`, `COLLECTION.md`, `STATUS.md` (đã đọc đủ ba file); các nhóm khác đều được nhắc ở `PROCESSING.md`/`COLLECTION.md`.

### Khoảng trống kiểm thử

Có test: collect, process, refine_vietnamese, merge ×3, audit_overlap, respan ×2, gemma supervisor. **Không có test**: `double_check_ocr`, `refine_language_models`, `repair_english_ocr`, `audit_*` (trừ overlap), `reconcile`, `reread_*`, `compare_*`, toàn bộ `ocr_local_*`/`ocr_colab_*`, `plan_*`, `report_direct_coverage`, `run_eval`, nhóm một lần. Test hiện có dùng fixture sinh sẵn; không chứng minh chất lượng OCR/dịch.

## Kết quả check_docs

Lệnh: `python3 scripts/check_docs.py` (thư mục gốc repo, không mạng, không phụ thuộc ngoài).

Lần chạy đầu bị bộ phân loại quyền của công cụ từ chối tạm thời (lỗi tạm thời, không phải lỗi script); chạy lại thành công:

```text
PASS: 30 Markdown documents; 173 local links; required files present.
Scope: local targets and basic formatting; external URLs, anchors, and runtime behavior are not tested.
EXIT=0
```

Ý nghĩa: link nội bộ và định dạng cơ bản hợp lệ. Không kiểm: URL ngoài, anchor, hành vi runtime, nội dung số liệu, và `scripts/` (không kiểm script có được tài liệu nhắc hay không). Số tài liệu 30 là trước khi thêm file này; file này chưa được liên kết từ `docs/README.md` vì ràng buộc của nhiệm vụ cấm sửa file khác. `git diff --check` và `python3 -m unittest discover -s scripts/tests -v` **chưa chạy** ở phiên này.

## Khoảng trống

1. **Không có đánh giá nghĩa ở đâu cả** (L4 = 0). Mọi cặp song ngữ, 12 nhóm dịch nháp 003, 1.124 cặp 002 và các mục memory đều là ứng viên.
2. **Chưa có ground truth OCR/dàn chữ.** Chỉ có chẩn đoán nhỏ (17 dòng, 8 trang, 4 trang xem tay), không held-out. Manga109 không có ảnh; 003 chỉ có layout nháp.
3. **MangaDex mới là một phần**: nội dung 004 chủ yếu từ pilot; tiến độ chạy tự động và OCR quy mô lớn (49.744 job) không có số kết thúc trong tài liệu; số liệu cần đọc lại từ `automation/status.json` và `processing/status.json`.
4. **Quyền phân phối chưa giải quyết**: manga (tác giả Sato có điều kiện riêng, không cho Kindle/ebook, phải báo cáo), Jump+ cấm, AJKF/Nichibunken chưa rõ, Wiktionary/EDRDG/Tatoeba cần attribution CC BY-SA/BY. Chưa pack nào đủ điều kiện công khai.
5. **Provenance Tatoeba chưa join đầy đủ** (ja/cmn–vi chưa có detailed export); 470 cặp trùng en–ja chưa làm sạch.
6. **Mã nghiên cứu chưa vào Git** và lẫn với script một lần cùng dữ liệu cục bộ.
7. **Chưa có schema chung** cho cờ trạng thái (`screened_only`/`ai_approved`/`human_approved`) khớp với `AGENTS.md`.
8. Thiếu từ điển/văn hóa Trung–Hàn mới (theo D-034 chủ động bỏ qua), thiếu nguồn xưng hô theo ngữ cảnh.

## Đề xuất nối vào app

Nguyên tắc: chuỗi script nghiên cứu là **công cụ dựng dữ liệu đánh giá và gói tri thức**, không phải worker của app. App dựa trên runtime fork (`manga-translator-ui`) có OCR/dịch/dàn chữ riêng; đừng nhúng chuỗi triage OCR nhiều bước vào app.

**Gói tri thức (knowledge pack)** — theo [STORAGE.md](../../data/STORAGE.md), pack có provenance, license, phiên bản, phạm vi:

- Pack từ điển: JMdict_e + JMnedict + KANJIDIC2 (EDRDG), OEWN, Kaikki en–vi và ja–vi. Chuẩn hóa vào SQLite/FTS có thể dựng lại; giữ attribution, hash export, notice license; lọc ja–vi bỏ tên riêng/romanization/nghĩa rỗng và đánh dấu đây là bộ hạn chế. Từ điển chỉ là bằng chứng nghĩa, không áp quy ước đặt tên của truyện.
- Pack ví dụ câu: Tatoeba/OPUS chỉ làm ví dụ phong cách có phạm vi và nhãn alignment; không dùng làm translation memory chính. Loại cặp trùng đã gắn cờ.
- Pack văn hóa: ba draft AJKF chỉ là ví dụ định dạng; chưa đóng gói.
- Mẫu memory (Pepper&Carrot 51 mục, 003 55 mục) làm **ví dụ schema** cho trích xuất ngữ cảnh trong `runtime/` (đã có prototype trích context từ OCR, lọc chronology), không phải kiến thức dùng chung.
- Mọi pack giữ `distribution=not_released` đến khi giải quyết quyền.

**Benchmark** — nối với [EVALUATION.md](../../quality/EVALUATION.md), tách riêng từng track:

- OCR theo ngôn ngữ (JA, EN, VI): lấy crop/trang đã xem tay, gán nhãn chữ chuẩn, đo CER/WER (không dùng độ giống chuỗi thô như `run_eval.py`), báo cáo theo ngôn ngữ và theo chất lượng ảnh; giữ `data-saver` vs gốc tách riêng.
- Track EN–VI và JA–VI báo cáo riêng, hold-out theo tên tác phẩm, không đưa đáp án tiếng Việt và chương sau vào ngữ cảnh (theo COLLECTION.md).
- Track dàn chữ: dùng lettering tiếng Việt từ MangaDex làm tham chiếu chỉ sau khi xác minh cùng trang/vùng thoại, text đúng, đọc được.
- Track ngữ cảnh/chronology: dùng bộ Pepper&Carrot và 003 làm fixture nhỏ.
- Chuyển `benchmark-30` thành bộ tài liệu hóa có schema, nguồn crop, ngày, và công bố kết quả chỉ khi có quy trình lặp lại.

## Checklist

Ưu tiên cao (chặn tiến độ hoặc rủi ro dữ liệu):

- [ ] Quyết định chuyển hoặc đưa vào `.gitignore` hai file `cleaned_*.json` và mọi output dữ liệu trong `scripts/`; kiểm nội dung trước khi commit bất cứ thứ gì (không đưa văn bản truyện/bản dịch vào Git).
- [ ] Chạy `python3 -m unittest discover -s scripts/tests -v` và `git diff --check` ở một phiên được phép, ghi kết quả.
- [ ] Gỡ hard-code đường dẫn và việc tự nạp thông tin xác thực khỏi `run_eval.py` (dùng biến môi trường trong runtime tin cậy, như `respan_image_read.py`), hoặc loại bỏ nếu bị `respan_vision.py` thay thế; ghi kết quả benchmark-30 vào tài liệu hoặc không trích.
- [ ] Lưu trữ nhóm script một lần (batch_0014/0026/13/0444/0439/0458/0466/1318, `clean_*`, `generate_result_*`, `dump_*`, `inspect_1318`, `verify_1318`) vào một thư mục `scripts/oneoff/` ngoài repo hoặc xóa sau khi xác nhận kết quả đã được dùng.
- [ ] Thêm trạng thái `ai_approved` vào schema nghiên cứu cho khớp `AGENTS.md`.

Ưu tiên vừa:

- [ ] Gộp `respan_image_read` vào `respan_vision` (hoặc để wrapper); xử lý chồng chéo `refine_language_models` và `double_check_ocr`.
- [ ] Chọn một đường chuyển Colab (shard Drive) và ghi hai đường còn lại là lưu trữ, hoặc bỏ nhánh Colab nếu Boxes đủ.
- [ ] Thêm test cho `double_check_ocr`, `repair_english_ocr`, `audit_*`, `reconcile`, `reread_*`, `plan_*`, `report_direct_coverage`.
- [ ] Cập nhật số liệu hiện tại từ ledger (`automation/status.json`, `processing/status.json`) vào STATUS/RESEARCH-004; sửa `docs/README.md` ngày cập nhật và thêm liên kết tới file này.
- [ ] Tách PROCESSING.md (hơn 200 dòng, trộn nhiều công cụ) thành nhánh OCR hạng nhì, chuyển tải phân tán và vision gateway; xóa/đánh dấu đoạn Colab đã lỗi thời.
- [ ] Dọn tên mount cục bộ và nhãn ổ cứng khỏi tài liệu công khai.

Ưu tiên thấp / sau:

- [ ] Hoàn thành pilot Manga ba tác phẩm (003) hoặc đóng nó và dùng 004 thay thế; xác minh Manga109-s khi có đường dẫn grant của người dùng.
- [ ] Join detailed export Tatoeba cho ja/cmn–vi; làm sạch 470 cặp trùng en–ja.
- [ ] Định nghĩa quy trình thẩm định L4 (ví dụ đối chiếu 100–300 cặp, ghi người/model/phiên bản đánh giá) trước khi nói tới pack.
- [ ] Xác định đường nối dữ liệu → pack → RAG của `runtime/` (SQLite + vector index dựng lại được) và thử với một pack từ điển nhỏ.
