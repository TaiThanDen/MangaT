# QA đã chạy, mâu thuẫn tài liệu và tiêu chí nghiệm thu

Cập nhật: 2026-11-30. Đây là ghi chú rà soát (chỉ đề xuất), không thay đổi quyết định sản phẩm. Trạng thái yêu cầu/đề xuất vẫn do [decision register](../../decisions/DECISIONS.md) sở hữu; bằng chứng đánh giá do [EVALUATION](../../quality/EVALUATION.md) sở hữu.

Phạm vi và giới hạn của lần rà soát:

- Chỉ đọc báo cáo, nhật ký, manifest, JSON/HTML tóm tắt và danh sách tệp trong `qa-output/`. Không in nội dung truyện dài, không gọi mạng hay model, không đọc `.env`, khoá, token, cookie hay thư mục `.codex`/`.agents`/`.aws`.
- `qa-output/` nằm trong `.gitignore` (`/qa-output/`) nên không được Git lưu. Các con số dưới đây lấy từ nhật ký/manifest cục bộ và từ EVALUATION.md; thời lượng chạy chỉ là ước lượng từ thời điểm sửa tệp (mtime), không phải số đo chính thức.
- Ảnh trang không được mở lại; nhận định chất lượng lấy từ các mục đã ghi trong EVALUATION.md.

## 1. Các lần QA đã chạy

Tất cả nằm dưới `qa-output/`, tạo trong ngày 2026-11-30, trên cùng tác phẩm thử nghiệm (*Oukoku e Tsuzuku Michi*, bản tiếng Anh sang tiếng Việt).

| Thư mục | Giờ (mtime) | Mục đích | Tạo ra gì | Kết luận chất lượng |
| --- | --- | --- | --- | --- |
| `mangat-ch11-blind-20261130` | ~07:12 | Đường cơ sở "mù" cho chương 11: bản Anh làm đầu vào duy nhất, ngữ cảnh rỗng (`context: []`), Gemini 2.5 Flash-Lite, worker Qt chạy CPU | `manifest.json` (SHA-256 từng trang và từng file vùng), `baseline/` 19 PNG, `regions/` 19 JSON, `vision/` 2 JSON thăm dò (trang 9, 12) | Hoàn tất 19/19 trang, 136 vùng. Đây là mốc cố định để so sánh, nhưng số vùng chỉ đo đầu ra, không đo độ phủ hay chất lượng. Lỗi tái hiện được: xưng hô sai hướng/nhóm, sai chiều người nghe theo giới tính, tên khác nhau giữa các bản, số liệu OCR sai ở bản tham khảo, cắt âm tiết khi dàn chữ. Phần thăm dò bằng ảnh chọn mẫu sau khi đã xem holdout nên chỉ là bằng chứng chẩn đoán. |
| `mangat-ch11-continuation` | ~07:18–07:22 | Dịch chương 11 với "ký ức lịch sử" từ chương 1–10 (23 ghi chú do Codex biên soạn) | `history-prompt.json`, `library.sqlite3`, `worker.log`, `worker-live.log`, `codex-replay/` (trang 9 và 12: PNG + JSON + `locked.json` có hash). Thư mục `continued/` không có ảnh | Worker không hoàn thành: lần đầu lỗi kiểm tra schema (`mangat_context.*.evidence_ids` nhận list thay vì chuỗi), lần chạy trực tiếp tới Gemini thì HTTP 429 (hết quota) và dừng với "No completed baseline". Chỉ còn bản phát lại bằng một translator khác (Codex) cho 2 trang đã xem trước, nên không tách được tác động của bộ nhớ và không đánh giá được cả chương. |
| `mangat-ch11-auto` | ~07:29–07:33 | Trích bộ nhớ tự động bằng `gemini-3.1-flash-lite` từ OCR tiếng Việt chương 1–10 (5 trang mỗi chương), rồi dịch chương 11 | `extraction.json/log` (49 ghi chú hợp lệ: 15 short, 16 long, 12 term, 4 address, 2 style; 23 mục được chọn vào ngữ cảnh), `history-prompt.json`, `library.sqlite3`, `translation.log`, `continued/` 7 PNG | Phần trích xuất chạy xong. Phần dịch bị dừng khi đổi mục tiêu thử nghiệm (chỉ ra 7 ảnh, khớp ghi chú trong EVALUATION là loại khỏi đánh giá). Không có kết luận chất lượng bản dịch; chỉ rút ra rằng ghi chú địa chỉ `Aegir → Carla` cũ có thể bị chọn cho ngữ cảnh nhóm không phù hợp. Nhật ký in "Frozen automatic history 23" cạnh tổng số theo loại là 49, dễ gây nhầm (23 là số mục đã chọn, 49 là số đã lưu). |
| `mangat-ch3-auto` | ~07:34–08:12 | Thử nghiệm đầy đủ chương 3 (3.1 gồm 23 trang, 3.2 gồm 18 trang) với ngữ cảnh chỉ từ chương 1–2 | `prepare.log`, `history-prompt.json` (10 mục từ 13 ghi chú), `continued/` 41 PNG, `continued-locked.json` (đóng băng), `alignment.json` (38 mốc hình ảnh trên 40 trang tham chiếu YEros_Team), `comparison-data.json` + `comparison-batches/00–20.json`, báo cáo `doi-chieu-chuong-3.html` và `doi-chieu-tung-o.html`, `library.sqlite3`, `pages/` (ảnh nguồn đã nhập) | Hoàn tất 41/41 trang, 378 vùng có bản dịch (ước lượng ~17 phút, khoảng 25 giây/trang gồm gọi model). 114 vùng không có ứng viên khớp (gồm SFX và vùng cần xem ảnh). Lỗi lặp lại: xưng hô Lucy–Aegir đổi giữa `tôi/anh`, `ta/ngươi`, `ta/cậu` trong cùng cảnh còn tham chiếu dùng `chị/nhóc`; độc thoại nhân vật dùng sai ngôi; sai chữ số (3.000.000 thành 300.000); biệt danh thế lực (Liên minh Olga, Garland) chưa có trong ngữ cảnh. Các lệch này được ghi trong EVALUATION. Đối chiếu tự động chỉ mang tính dự kiến. |
| `mangat-ch3-page-continuity` | ~07:59–08:01 | Chạy lại 3 trang đầu chương 3 sau khi thêm `mangat_page_context` (ngữ cảnh liên trang) | `continued/` 3 PNG, `continued-locked.json`, `run.log`, `history-prompt.json` (cùng ngữ cảnh với ch3-auto) | Hoàn tất 3/3 trang (~2 phút). Trang 3 nhận được hai trang trước; biến thiên xưng hô giảm trên mẫu 3 trang, nhưng vẫn khác bản tham chiếu và lựa chọn đầu tiên vẫn chưa được kiểm chứng khi snapshot thiếu quy tắc. Mẫu quá nhỏ để kết luận. |

### So sánh với mục "Qt continuation pilot" trong EVALUATION.md

| Khía cạnh | Qt continuation pilot (trước đó) | Các lần QA ngày 2026-11-30 |
| --- | --- | --- |
| Quy mô | 1 trang xem trước bằng ảnh (chương 64, trang 6) và 1 trang chạy worker | Từ 3 trang đến trọn chương: 19 trang (blind), 41 trang (chương 3) |
| Nguồn ngữ cảnh | Cặp chương 63 Anh–Việt, 9 ví dụ được OCR xác nhận, ảnh thu nhỏ gửi lên model | Ghi chú rút từ OCR tiếng Việt có sẵn (chương 1–10 hoặc 1–2) hoặc bộ ghi chú Codex; chưa thấy chạy đường ghép cặp bằng ảnh quy mô chương |
| Model | Gemini (cùng model cho hai biến thể có/không ví dụ) | 2.5 Flash-Lite cho blind; 3.1 Flash-Lite cho ch11-auto và ch3. Khác model nên baseline blind không so trực tiếp được với biến thể có bộ nhớ của chương 11 |
| Kết quả | Dịch được ý chính, tên giữ nguyên, chữ Việt đọc được trong bóng, không cắt rõ rệt; ~116 giây lần đầu (kể cả tải model) | Chạy được cả chương và lộ rõ các lỗi hệ thống: xưng hô theo hướng và theo nhóm, chữ số, bí danh mới, ngắt âm tiết |
| Chưa chứng minh | Lợi ích của ngữ cảnh ghép cặp, thời gian cả chương, cập nhật bộ nhớ chương | Lợi ích của bộ nhớ (chưa có điều kiện đối chứng cùng translator và cùng cài đặt), độ chính xác tổng thể, độ bền khi hết quota |

Nhận định: các lần chạy mở rộng pilot từ "đường ống chạy được" sang "chạy trọn chương", nhưng vẫn chưa có so sánh có kiểm soát giữa không bộ nhớ và có bộ nhớ trên cùng translator, nên chưa thể khẳng định cải thiện. Đây vẫn là bằng chứng chẩn đoán/prototype, không phải benchmark phát hành.

### Điều EVALUATION.md chưa ghi hoặc ghi chưa đủ

- Lỗi kiểm tra schema `evidence_ids` (list so với chuỗi) làm worker lịch sử thất bại ở lần chạy đầu của `mangat-ch11-continuation`. Cần xác nhận đã sửa trong mã (lần chạy trực tiếp sau đó đã tới Gemini nên có vẻ đã qua bước này, nhưng chưa có kiểm tra tự động ghi nhận).
- Kết quả "dừng vì HTTP 429, không có bản thử lại/tiếp tục" cho thấy khả năng resume khi hết quota chưa được thử; chạm AC-10.
- Thời lượng, số request và token/chi phí của cả chương chưa được ghi; chỉ có ước lượng mtime ở trên.
- Trạng thái đầu đề EVALUATION ("một chẩn đoán văn bản và một pilot Qt một trang") đã lỗi thời so với các lần chạy cả chương.
- `qa-output/` không vào Git, nên tài liệu cần chỉ định cách tái tạo (script `prepare.py`, `run-worker.py`, `assess.py` đang nằm trong chính thư mục này) hoặc lưu bản manifest đã loại nội dung truyện ở nơi được phép.

## 2. Mâu thuẫn và nội dung lỗi thời trong tài liệu

Mức ưu tiên: **Cao** = gây hiểu sai trạng thái hoặc mâu thuẫn trực tiếp; **TB** = lỗi thời nhưng ít gây hại; **Thấp** = ngày tháng hoặc văn phong.

| # | Vị trí | Hiện đang nói | Thực tế / mâu thuẫn | Đề xuất sửa | Ưu tiên |
| --- | --- | --- | --- | --- | --- |
| 1 | `docs/work/ROADMAP.md` dòng 3 | "no runtime task is implemented" | Thư mục `runtime/` có app Qt, thư viện MangaT, native host và extension; các pilot ngày 2026-11-30 đã chạy trọn chương | Đổi trạng thái thành "prototype tồn tại, chưa có tác vụ nào đạt tiêu chí thoát"; thêm cột Trạng thái (prototype/chưa làm) cho từng task | Cao |
| 2 | `ROADMAP.md` mục "Phase 4" | Companion browser extension nằm ở Phase 4 (tuỳ chọn) | D-020 là yêu cầu đã ghi nhận ("desktop first ... plus a companion extension"), và extension MangaDex đã có trong `runtime/mangat_extension` | Chuyển extension vào Phase 1/2 (liên quan SOURCE-001/SOURCE-002); chỉ để lại nguồn/ngôn ngữ bổ sung ở Phase 4 | Cao |
| 3 | `ROADMAP.md` (Foundation/Phase 1) | Không có task cho luồng tiếp tục chương, bộ nhớ chương, intake hai liên kết, QA đối chiếu | Các hạng mục này đã có prototype và nằm trong STATUS, D-037, D-038, O-010 | Thêm các task (ví dụ CONT-001, MEMORY-002, QA-001) kèm exit evidence tương ứng; SPIKE-001 ghi rõ đã bắt đầu qua fork | Cao |
| 4 | `docs/product/REQUIREMENTS.md` dòng 3 và mục "Initial vs later" | "No requirement below is implemented yet"; extension là "Later" | Mâu thuẫn với D-020 (captured requirement, desktop first + extension) và với prototype hiện có | Ghi trạng thái từng FR (FR-01, FR-03, FR-04, FR-05, FR-09 có prototype một phần); chuyển extension sang Core/Progressive | Cao |
| 5 | `REQUIREMENTS.md` mục "Editorial state" | "Approved: explicit editorial approval" | D-036 và AGENTS.md: bản duyệt bởi AI là chuẩn cơ sở, không đòi `human_approved` | Làm rõ hai mức: AI-approved (mặc định, đọc được ngay) và human-reviewed (tuỳ chọn); ghi vào D-036 là nguồn chuẩn | Cao |
| 6 | `docs/architecture/TRANSLATION.md` mục "Memory publication and revisions" | Claim/term giữ trạng thái proposed trừ khi được review rõ ràng | Mâu thuẫn với D-036 (AI-approved là chuẩn cơ sở) và với chương trình bộ nhớ tự động của prototype | Thống nhất thuật ngữ: trạng thái = provisional/AI-approved/edited; nêu điều kiện hạ cấp khi thiếu bằng chứng | TB |
| 7 | `docs/architecture/OVERVIEW.md` dòng 3 | "No runtime components exist yet" | Có Python/Qt worker, native host, extension Chrome, SQLite thư viện | Đổi thành "baseline đề xuất + prototype Qt cục bộ"; thêm sơ đồ hiện trạng tách khỏi sơ đồ mục tiêu | Cao |
| 8 | `OVERVIEW.md` mục "Proposed process model" và `TECHNOLOGY.md` ("Why Electron is currently preferred") | Electron + React + JSON-RPC stdio là hướng ưu tiên | Runtime thực tế là PySide6/Qt trên fork `manga-translator-ui`; D-021 (Proposed) và O-003 (Open) chưa phản ánh việc đã tiến hành trên Qt | Ghi một quyết định mới hoặc cập nhật D-021/O-003: Qt prototype hiện là đường đang chạy, Electron là phương án đối chiếu; không chọn nhà cung cấp trả phí khi chưa được cho phép | Cao |
| 9 | `OVERVIEW.md` dòng 41 | "A future extension can use a native host..." | Native host và extension đã được xác minh trong profile Chrome của người dùng (theo STATUS) | Chuyển thành mô tả hiện trạng prototype, nêu giới hạn (Chrome trên Linux, bản unpacked) | TB |
| 10 | `docs/architecture/TECHNOLOGY.md` dòng 3 và bảng upstream | "not installed dependencies"; fork "not imported into this repository" | `runtime/` là checkout riêng của fork (nhưng hiện hiển thị là thư mục chưa theo dõi `?? runtime/` trong repo chính) | Ghi rõ quan hệ: checkout lồng, không phải submodule, không được `git add`; nếu muốn theo dõi thì quyết định submodule hay tham chiếu và cập nhật `.gitignore` | Cao |
| 11 | `docs/README.md` dòng 3 | "Updated: 2026-11-18. This is a planning repository" và quy tắc "application code are not included" | Repo nay tham chiếu một runtime prototype cục bộ; router không có mục cho `docs/work/areas/` | Cập nhật ngày, đổi mô tả thành "tài liệu trước, có prototype runtime cục bộ riêng"; thêm dòng router cho tệp này | TB |
| 12 | `/AGENTS.md` dòng 5 | "The repository is currently documentation-first. Do not describe planned features ... as implemented." | Vẫn đúng với nguyên tắc nhưng thiếu cách nói về prototype: dễ bị hiểu "không có runtime" | Bổ sung: runtime nằm ở `runtime/` (checkout riêng); mô tả prototype là "prototype cục bộ" kèm bằng chứng; nhắc chạy kiểm tra runtime khi sửa mã (dòng "when runtime code exists" nay đã áp dụng) | TB |
| 13 | `docs/work/STATUS.md` mục "Current state" (dòng 7) | "There is no runnable app, application API connector, application model integration..." | Mâu thuẫn với các đoạn sau trong chính STATUS (Chrome companion, Qt library, xác thực Gemini, pilot dịch/dàn chữ) | Viết lại đoạn mở đầu: "Có prototype Qt cục bộ; chưa có app phát hành, benchmark phát hành hoặc dịch vụ"; liệt kê trạng thái từng khối | Cao |
| 14 | `STATUS.md` mục "Next implementation step" | "A full-chapter run ... remain acceptance work" và "Live translation ... was not part of these checks" | Đã có chạy trọn chương 19 trang và 41 trang với Gemini trực tiếp; còn lại là kiểm chứng chất lượng, đối chứng có kiểm soát, khả năng resume | Cập nhật bước tiếp theo: đối chứng cùng translator, chương xác nhận, kiểm tra xưng hô theo hướng và theo nhóm, kiểm tra rò rỉ spoiler | Cao |
| 15 | `docs/quality/EVALUATION.md` dòng 3 | "textual diagnostic and a one-page Qt pilot" | Chứa thêm blind chương 11, ch11 continuation, ch11 auto-extraction, chương 3 (41 trang) và ch3 page-continuity | Cập nhật dòng trạng thái; thêm bảng "Run registry" (tên thư mục, translator/model, bộ nhớ, trạng thái, hash đóng băng) | TB |
| 16 | `EVALUATION.md` mục "Automatic extraction..." và "Chapter 11 continuation..." | Mô tả "run bị ngắt, loại khỏi đánh giá" nhưng không nêu lỗi schema `evidence_ids` và việc `continued/` rỗng | Nhật ký worker cho thấy lỗi kiểm tra và HTTP 429 | Thêm một câu nêu hai nguyên nhân và trạng thái sửa lỗi; nêu rõ chưa có bản chạy Gemini hoàn tất cho điều kiện "có bộ nhớ lịch sử" của chương 11 | TB |
| 17 | `EVALUATION.md` và `TRANSLATION.md` ("Proposed continuation flow, pending review") | Ghi "proposed" cho cả phần đã có prototype (`mangat_page_context`, hàng đợi bộ nhớ chương) | Tiêu đề chưa phân biệt "đã có prototype" với "đề xuất" | Gắn nhãn rõ trong từng tiểu mục: Prototype / Proposed / Open | TB |
| 18 | `docs/decisions/DECISIONS.md` dòng 11 | "Implemented ... No runtime decision currently has this status" | Một số quyết định đã có prototype có kiểm chứng một phần (D-020 extension, D-037 bộ nhớ chương, D-038 cặp bản phát hành) | Thêm trạng thái "Prototype (một phần)" kèm tham chiếu bằng chứng; không đặt Implemented cho đến khi kiểm chứng đủ | TB |
| 19 | `DECISIONS.md` O-001 | Mặc định provider/model chưa chọn | Các pilot dùng Gemini 2.5/3.1 Flash-Lite cho thử nghiệm; có nguy cơ bị hiểu là đã chọn | Ghi rõ "chỉ dùng cho thử nghiệm, không phải lựa chọn mặc định"; ghi lại các model nào đã dùng ở đâu | TB |
| 20 | `DECISIONS.md` ngày "Updated: 2026-11-29", `docs/product/OVERVIEW.md` "2026-11-17", `docs/data/SOURCES.md` "2026-11-18", `docs/product/OVERVIEW.md` dòng 22 ("Browser extensions are a later companion") | Ngày cũ và lời "later companion" | Lệch với D-020 và hiện trạng | Làm mới ngày khi sửa nội dung; sửa dòng 22 theo D-020 | Thấp |
| 21 | `docs/architecture/DATA_MODEL.md` dòng 3 | "no database migration has been implemented" | Runtime có `mangat_store.py` và `mangat_memory.py` lưu thư viện/bộ nhớ SQLite | Thêm mục "Hiện trạng prototype" ánh xạ thực thể prototype với mô hình khái niệm; giữ nguyên ghi chú chưa có migration chính thức | TB |

## 3. Tiêu chí nghiệm thu cho mục tiêu cuối

Mục tiêu: người đọc dán một liên kết, đọc trọn một chương đã dịch tự động và dàn chữ, xưng hô và tên riêng nhất quán giữa các chương, không lộ nội dung về sau, chỉnh sửa là tuỳ chọn.

Quy ước: ngưỡng số là **đề xuất ban đầu cho pilot**, chờ quyết định của người dùng theo O-007; không phải điểm chất lượng phổ quát. Cột "Hiện trạng" tóm tắt mức bằng chứng đã có.

| ID | Tiêu chí | Cách đo / bằng chứng yêu cầu | Đề xuất ngưỡng pilot | Hiện trạng | Liên hệ |
| --- | --- | --- | --- | --- | --- |
| G1 | Nhập chương từ liên kết | Dán liên kết MangaDex (hoặc nút extension) và nhận đủ trang đúng thứ tự; so sánh số trang/thứ tự với nguồn; không trùng, không thiếu | 0 trang thiếu/trùng trên mọi chương thử | Một phần: 31 trang nhập từ extension (STATUS), các chương Anh/Việt đã nhập trong QA | FR-01, AC-01 |
| G2 | Dịch tự động không gián đoạn | Cả chương chạy từ đầu đến cuối mà không có hộp thoại hỏi kiến thức chuyên môn; vùng lỗi hiển thị trung thực | Mọi vùng OCR không phải SFX phải có trạng thái: đã dịch, bỏ qua có lý do hoặc phương án dự phòng | Một phần: chạy được 19 và 41 trang; chưa có báo cáo độ phủ theo vùng | FR-03, FR-14, AC-02, AC-11 |
| G3 | Dàn chữ đọc được | Duyệt mọi trang của ít nhất một chương: chữ Việt có dấu đủ, không cắt, không tách âm tiết giữa từ, có nút xem bản gốc và phương án dự phòng | 0 trang bị cắt mất nghĩa; lỗi tách âm tiết/tràn bóng được liệt kê và phải giảm so với lần trước | Chưa đạt: lỗi tách `[BR]` và dòng dài ra ngoài bóng đã ghi nhận | FR-05, FR-07, AC-04, AC-06, AC-07 |
| G4 | Xưng hô nhất quán theo hướng | Lập bảng cặp (người nói, người nghe, ngôi nhóm) cho mỗi cảnh; đo độ ổn định trong cảnh và so với quy tắc đã xác minh ở chương trước; hướng ngược và lời độc thoại xét riêng | Không đổi cặp trong cùng cảnh khi chưa có bằng chứng; mọi cặp có quy tắc xác minh trước đó phải áp dụng; tỉ lệ cụ thể do người dùng quyết định | Chưa đạt: ch3 đổi giữa nhiều cặp trong cùng đoạn; mẫu 3 trang cho thấy cải thiện nội cảnh | FR-09, AC-09 |
| G5 | Tên riêng và thuật ngữ nhất quán | Mỗi tên/thuật ngữ có dạng chuẩn, bí danh và bằng chứng; kiểm tra cùng một tên không đổi dạng giữa các chương; bí danh mới giữ riêng đến khi có bằng chứng | 0 tên đã khóa bị đổi dạng; chữ số khớp pixel/OCR nguồn | Chưa đạt: Schwartz/Schwarz, Liên bang/Liên minh Olga, 3.000.000 thành 300.000 | FR-08, AC-02, AC-08 |
| G6 | Không lộ spoiler | Mọi bản ghi bộ nhớ đưa vào lời nhắc có `known_from` không sau chương hiện tại; ghi lại ID bằng chứng của từng lời nhắc; chạy một "canary" (sự kiện sau chương hiện tại) không được xuất hiện trong lời nhắc hay kết quả; tóm tắt không sinh từ chương tương lai | 0 bản ghi tương lai trong lời nhắc; 0 canary trong đầu ra | Chưa có kiểm thử tự động; chỉ có bộ lọc "chương trước" theo thiết kế | AC-09, D-031 |
| G7 | Chỉnh sửa tuỳ chọn, không bắt buộc | Đọc xong chương mà không cần mở trình sửa; vào trình sửa rồi quay lại giữ nguyên vị trí và dự án; sửa một câu/thuật ngữ có phạm vi (một lần xuất hiện hay quy ước dự án) và chỉ làm mất hiệu lực đầu ra bị ảnh hưởng | AC-08 và AC-12 đạt trên một chương mẫu | Chưa kiểm chứng đầy đủ (kiểm tra bằng dữ liệu giả cho điều hướng và tiếp tục đọc) | FR-08, AC-08, AC-12 |
| G8 | Bền vững và tiếp tục sau lỗi | Ngắt worker hoặc gặp 429 giữa chương; tiếp tục từ điểm lưu mà không trùng đầu ra đã ghi; thông báo hết quota là chặn vận hành chứ không phải câu hỏi chuyên môn | Tiếp tục thành công, 0 bản ghi trùng | Chưa đạt: lần chạy 429 không có thử lại hoặc tiếp tục | AC-10 |
| G9 | Có thể tái lập và không rò rỉ đánh giá | Mỗi lần QA có manifest: nguồn, model, tham số, hash snapshot ngữ cảnh, hash đầu vào/đầu ra, thời gian, số request/token, lỗi; bản tham chiếu holdout không vào lời nhắc; hai điều kiện so sánh dùng cùng translator và cài đặt; có một chương xác nhận riêng | Đủ manifest cho mọi lần chạy tính vào kết luận | Một phần: `manifest.json` và `continued-locked.json` có; chưa thống nhất định dạng và thiếu số liệu chi phí | EVALUATION |
| G10 | Hiệu năng và chi phí được báo cáo | p50/p95 mỗi trang, tổng mỗi chương, số lần thử lại, lỗi quota, bộ nhớ đỉnh | Chỉ báo cáo; ngưỡng đặt sau pilot | Mới có ước lượng thô (~25 giây/trang) | EVALUATION "Measures" |

Phương pháp chấm tối thiểu: tách điểm theo ý nghĩa, xưng hô/giọng, tên và số, độ phủ, dàn chữ; người đánh giá thông thạo ngôn ngữ nguồn xem các cảnh khó; kiểm tra LLM chỉ là tín hiệu phụ. Chọn kịch bản đóng băng, một chương xác nhận không dùng để tinh chỉnh, và đối chứng "chỉ nguồn", "thêm quy tắc xưng hô có hướng cùng ngữ cảnh gần", "thêm truy xuất xa".

## 4. Checklist

Tài liệu (đề xuất, chưa thực hiện):

- [ ] Sửa ROADMAP: trạng thái prototype, đưa extension khỏi Phase 4, thêm task cho luồng tiếp tục chương và QA (hàng 1–3).
- [ ] Sửa REQUIREMENTS: trạng thái từng FR, bỏ "extension là Later", thống nhất AI-approved với D-036 (hàng 4–5).
- [ ] Sửa OVERVIEW, TECHNOLOGY, DECISIONS về Electron so với Qt, trạng thái Implemented/Prototype, ghi nhận model thử nghiệm không phải lựa chọn mặc định (hàng 7–10, 18–19).
- [ ] Viết lại phần "Current state" và "Next implementation step" của STATUS (hàng 13–14).
- [ ] Cập nhật tiêu đề EVALUATION, thêm "Run registry", ghi lỗi schema `evidence_ids` và HTTP 429 (hàng 15–17).
- [ ] Cập nhật README router, AGENTS.md, ngày cập nhật cũ, DATA_MODEL (hàng 11–12, 20–21).
- [ ] Quyết định cách quản lý `runtime/` (checkout riêng, submodule hay bỏ qua) và ghi vào TECHNOLOGY.
- [ ] Chạy `python3 scripts/check_docs.py` và `git diff --check` sau khi sửa.

QA và nghiệm thu:

- [ ] Chạy lại chương 11 với bộ nhớ lịch sử bằng đúng translator của baseline (hoặc lặp baseline bằng model thứ hai), khi quota cho phép.
- [ ] Thêm khả năng resume và kiểm thử khi gặp 429 (G8).
- [ ] Thêm kiểm thử tự động cho schema `evidence_ids` và cho bộ lọc chương/`known_from` (G6).
- [ ] Thêm kiểm tra chữ số và bí danh mới trước khi dàn chữ (G5).
- [ ] Thêm kiểm tra ngắt âm tiết/tràn bóng như một ràng buộc có thể chạy được (G3).
- [ ] Chọn một chương xác nhận chưa dùng để tinh chỉnh và đóng băng trước khi lấy bản tham chiếu.
- [ ] Chuẩn hoá manifest cho mọi lần QA (hash, model, tham số, thời gian, request/token, lỗi).
- [ ] Người dùng phê duyệt ngưỡng pilot cho G1–G10 (O-007).
