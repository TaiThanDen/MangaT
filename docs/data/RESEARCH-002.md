# DATA-RESEARCH-002 — mẫu truyện có văn cảnh

Ngày thực hiện: 2026-11-17. **Đã thực hiện một pilot dữ liệu**, chưa hoàn thành toàn bộ mục tiêu tám nhóm. Không có connector/app/DB mới được triển khai, OCR/dịch/render benchmark hoặc human-approved pack.

## Mục tiêu và lựa chọn

Theo yêu cầu tiếp theo, chuyển từ câu rời sang một chuỗi có thể đi từ **ảnh trang → edition → vùng chữ → đoạn/người nói → đối bản ứng viên → thuật ngữ/sự kiện/xưng hô có bằng chứng**. Ngân sách tải thử 500 MiB, kiểm tra dung lượng ổ trước; không format, tải model, font hoặc file Krita lớn.

Chọn [Pepper&Carrot](https://www.peppercarrot.com/en/webcomics/index.html), webcomic của David Revoy, vì có nhiều tập liên tục, nguồn chữ SVG, một số transcript, credit theo bản ngôn ngữ và quyền dùng lại rõ. [Hướng dẫn chính chủ](https://www.peppercarrot.com/en/documentation/010_Translate_the_comic.html) quy định đóng góp bản dịch trên website theo CC BY 4.0; [trang nguồn tập 1](https://www.peppercarrot.com/en/webcomic-sources/ep01_Potion-of-Flight.html) cung cấp attribution và asset. Đây là mẫu webcomic phương Tây cho nghiên cứu relay/lettering, **không đại diện Manga nguyên tác Nhật/Trung/Hàn**.

Nguồn text cố định ở commit Framagit `279b6145020079d88b2e0491317b0baf145c851c`; trang web/ảnh render có snapshot hash/thời điểm riêng, không giả định cùng revision với Git. Đọc qua API công khai và link download chính chủ; không fork/clone toàn repo hoặc vượt trang kiểm tra bot. Không thực thi code lấy từ upstream.

## Đã thu thập và tạo gì

| Artifact | Kết quả thực tế | Ranh giới |
| --- | ---: | --- |
| Chuỗi tập | 1–6 liên tiếp | Tập 3–4 và 6 theo mạch cuộc thi; tập 5 là tập lễ hội xen kẽ, không gắn cả sáu thành một cảnh liên tục |
| Edition theo tập/ngôn ngữ | 31 | Anh/Nhật/Trung/Hàn/Việt cho cả sáu, thêm Pháp tập 6 |
| Vị trí trang logic bản Anh và Việt | 47 mỗi bản | 35 trang nội dung, 6 header, 6 credit; không gọi 94 rendering là 94 trang truyện khác nhau |
| Asset ảnh | 113 | 108 rendering: 94 Anh/Việt, 11 Pháp tập 6, 3 trang mẫu Nhật/Trung/Hàn; thêm 5 artwork-only. 111 JPEG và 2 GIF |
| Vùng chữ nguồn SVG | 1.926 | Giữ dòng, style, ID, rect và transform; chưa có bbox pixel đã đăng ký chính xác |
| Đoạn transcript | 1.333 | Có vai/người nói, position, concatenate/whitespace theo nguồn khi được cung cấp |
| Alignment ứng viên | 2.958 | Khớp tập/trang/element ID; bao gồm SFX, title, credit và các hướng khác nhau |
| Tập con qua sàng lọc | 1.124 | Hai phía có text khớp duy nhất với transcript trên cùng trang; loại nhãn Title/Credits/Sound. Vẫn chưa duyệt đúng nghĩa |
| Tên nhân vật/vai | 7 | Từ PO tên chính chủ, có bằng chứng vai trong các tập; không nhập comment tiết lộ tương lai |
| Thuật ngữ riêng tác phẩm | 20 | Nhắc đến địa danh, tiền tệ, nguyên liệu, thuốc, cuộc thi; chưa chốt target term |
| Ghi chú sự kiện | 25 | Dẫn đến transcript và điểm được biết; phân biệt kỳ vọng/lời nhân vật với sự thật đã xác nhận |
| Trường hợp xưng hô | 6 | Có speaker, listener ứng viên, tình huống, phạm vi; không đặt đại từ Việt mặc định |
| Fixture chú thích hình | 1 trang / 5 vùng | Agent đã xem trang E03P01 Anh và ước lượng box caption/thoại/suy nghĩ/chú thích; chưa phải ground truth |

Tải **490 file duy nhất / 78.527.306 byte**. Manifest có 760 event do dùng lại file hoàn tất ở bước mở rộng; số event không phải số file mới. Không có yêu cầu tải thất bại trong manifest của đợt 002. Staging cuối đợt khoảng **85,08 MiB**, gồm raw, normalized, script và inventory; báo cáo byte chính xác nằm ở local `reports/final-summary.json`.

## Provenance phải tách theo từng tập

`info.json` bản Anh tập 1–5 ghi original version. Riêng [credit Anh tập 6](https://www.peppercarrot.com/en/webcomic-sources/ep06_The-Potion-Contest.html) ghi dịch bởi Alex Gryson, còn [credit Pháp tập 6](https://www.peppercarrot.com/fr/webcomic-sources/ep06_The-Potion-Contest.html) ghi bản Pháp là nguyên bản. Đã bổ sung nguồn chữ và ảnh Pháp tập 6 trước khi chốt dữ liệu.

Vì vậy **original language = en cho tập 1–5, fr cho tập 6**. Supplied language của từng edition giữ riêng. Biết nguyên ngữ không chứng minh bản Nhật/Hàn/Trung/Việt cụ thể dịch trực tiếp từ nguyên bản hay qua bản Anh; `translation_source_language` vẫn unknown nếu thiếu bằng chứng. Không suy nguyên ngữ từ quốc tịch tác giả, ngôn ngữ trang đang xem hoặc back-translation.

Credit art/scenario, dịch và proofreading được giữ từ từng edition. Tên người đóng góp là attribution nguồn, không phải kiểm định quy trình human/AI của từng thay đổi. Không gán điểm chất lượng chỉ vì xuất hiện trên website chính chủ. Một số text credit cũ nhắc license đời trước; giữ nguyên raw và dẫn chính sách/credit hiện tại, chưa xuất bản pack.

## Chuẩn hóa, context và điều kiện sử dụng

[Catalog metadata](research-002-catalog.jsonl) ghi nguồn, commit, ngôn ngữ, quyền và giới hạn. [JSON Schema](research-002-record.schema.json) kiểm tra envelope theo loại artifact; các kiểm tra tham chiếu/chronology được chạy bằng code riêng. Đây không phải schema DB ứng dụng hoặc hợp đồng import sản phẩm.

```text
DATA-RESEARCH-002/
  raw/source/                 # SVG, transcript, info.json, PO, notices tại commit
  raw/images/                 # asset JPEG/GIF nguyên vẹn
  evidence/                   # tree API, trang reader, policy và credit
  normalized/
    editions.jsonl
    assets.jsonl
    regions.jsonl
    transcript-segments.jsonl
    alignment-candidates.jsonl
    alignment-screened.jsonl
    glossary-candidates.jsonl
    story-memory-candidates.jsonl
    fixture-candidates.jsonl
  manifests/                  # URL/time/header/hash và schema/inventory
  reports/                    # page index, kiểm tra và thống kê cuối
  tools/                      # script nghiên cứu local, không phải connector app
```

Mỗi vùng chữ có edition/tập/trang, ID, raw locator/hash, supplied/original language, commit, hình học nguồn và context page. Giữ nguồn `flowRoot`/`text` cùng các dòng; không mặc định thứ tự XML là thứ tự đọc. Có 812 vùng khớp duy nhất transcript, 521 vùng có nhiều text trùng và 593 vùng chưa khớp. Nhãn người nói/position chỉ nối khi text khớp duy nhất; không ép nối mọi vùng.

Alignment dựa element ID là **candidate**, vì người dịch có thể tách/gộp, đổi ID hoặc giữ ID nhưng sửa nội dung. 1.124 cặp đã lọc là tập con của 2.958, không cộng hai số. Đó là các cặp vùng chữ, không nhất thiết là câu trọn; có nhiều hướng ngôn ngữ từ cùng một cảnh. `reference_eligible=false` cho cả tập con. Chưa có translation memory được chứng nhận.

Bộ nhớ 51 mục do assistant đọc text nguồn, ghi `agent_proposed`, `human_approved=false`, evidence segment và `known_from`. Tập 6 được trích từ edition Anh thì giữ rõ đó là edition dịch của bản Pháp, chưa đối chiếu nghĩa với Pháp. Listener trong xưng hô là suy luận ngữ cảnh có cờ, không phải annotation người duyệt. Bảy tên/vai từ PO là artifact riêng, không cộng thành 51 người/thuật ngữ mới.

PO toàn truyện có thông tin ở các tập sau. Không đưa các comment đó vào bộ nhớ pilot. Chỉ nhập biến thể tên cho vai đã có evidence trong 1–6; định nghĩa/quan hệ tương lai không đi theo biến thể tên. Bộ nhớ này chỉ có phạm vi research project Pepper&Carrot, không thành kiến thức chung cho tác phẩm khác.

Ảnh artwork-only là tài nguyên do tác giả cung cấp, dùng tham chiếu cleanup sau này; không gọi là ảnh nguyên bản được khôi phục bởi MangaT. SVG rect/transform chưa được đăng ký với tọa độ ảnh render; không dùng làm mask chuẩn. Một trang có box do assistant ước lượng chỉ là nháp chú thích. GIF được giữ nguyên và decode mọi frame; thiếu SVG ở một cảnh động không tự coi là tải thiếu trang.

## Kiểm tra đã chạy và mức độ sâu

- Parse mọi SVG/XML, JSON credit, transcript Markdown, PO reference được chọn; kiểm tra ID và tham chiếu giữa pair/region.
- Verify SHA-256 với 490 file tải duy nhất; source file có Git blob ID từ tree còn được kiểm tra SHA-1 blob khi lấy. Không dùng hash như chứng nhận đúng nội dung.
- Decode 113 asset, mọi frame của hai GIF; kiểm tra bản Anh/Việt có đúng cùng 47 vị trí trang. Không suy từ đó đã kiểm tra trực quan mọi trang.
- Validate tất cả JSONL chuẩn hóa bằng JSON Schema Draft 2020-12; kiểm tra fixture bbox nằm trong kích thước ảnh.
- Kiểm tra episode original/supplied language riêng; known-from bằng evidence đầu tiên. Ca kiểm tra context đến tập 3 trang 7 thấy ghi chú cà phê nhưng loại kết quả trao giải tập 6 và thuốc Genius tập 4.
- Giữ nguyên DATA-RESEARCH-001 và mọi thay đổi trước trong repo. Không đưa corpus/ảnh/nguồn text vào Git.

**L2:** acquisition, parsing, ID/hash, image decoding. **L3 giới hạn:** edition/chương/trang, transcript, tên và bộ nhớ có dẫn chứng; alignment mới là cấu trúc ứng viên. **L4:** chưa có đánh giá fidelity song ngữ độc lập; chưa gọi model dịch/evaluator. **L5:** chưa có pack được duyệt/phát hành. Không nâng cả nguồn lên L3/L4 chỉ từ một số bản ghi tốt.

Chưa chạy OCR (job không có Tesseract/model OCR đã thiết lập), render SVG, inpainting, dàn chữ, đo lỗi OCR hoặc đánh giá chất lượng dịch. Không tải/cài model nặng để lấp chỗ trống. Credit, SFX, đoạn lặp, câu ngắn và các bản thiếu transcript vẫn cần tách khi làm benchmark. Fixture chưa có mask/reading order chuẩn do người duyệt.

## So với tám nhóm mục tiêu

| Nhóm | Trạng thái sau đợt này |
| --- | --- |
| Từ điển/cách đọc | Giữ nền đợt 001; không mở rộng chỉ để tăng số lượng |
| Văn hóa/chuyên ngành | Mới có thuật ngữ trong tác phẩm; chưa có 100–200 hồ sơ văn hóa và nguồn Trung/Hàn |
| Metadata tác phẩm/edition | Làm sâu một tác phẩm, 31 edition theo tập; chưa khảo sát 30–50 tác phẩm |
| Manga có văn cảnh | Một webcomic, 6 tập/35 trang nội dung liên tiếp theo thứ tự xuất bản; chưa đủ 2–3 nguyên tác Nhật/Trung/Hàn |
| Novel dài | Chưa mở rộng mẫu Aozora của đợt 001 sang nhiều chương/đối bản |
| Cặp dịch/TM | 1.124 cặp vùng được lọc cấu trúc; chưa thẩm định sâu 100–300 cặp hoặc công nhận TM |
| Glossary/bộ nhớ | 7 tên/vai, 20 thuật ngữ, 25 ghi chú sự kiện, 6 xưng hô; chưa ép đủ 50–150 glossary mục |
| OCR/dàn chữ | Có ảnh và nguồn chữ cùng một fixture nháp; chưa đủ 50–100 trang ground truth hoặc benchmark |

**Dùng ngay trong nghiên cứu:** kiểm tra model dữ liệu, provenance, chronology, nhập asset và chuẩn bị review alignment theo trang. **Cần duyệt thêm:** fidelity, nghĩa/giọng/xưng hô, đối chiếu SVG–ảnh hiện tại, speaker/listener, box/mask và điều kiện đóng gói từng thành phần. **Không dùng làm chứng cứ đã đạt:** dịch nguyên tác Đông Á, OCR/typesetting tự động hoặc chất lượng dịch văn học.

Bước tiếp theo có giá trị nhất là thẩm định sâu một tập nhỏ vùng thoại từ mẫu này và hoàn thiện fixture, đồng thời tìm một nguồn nguyên tác Nhật/Trung/Hàn có quyền rõ để bổ sung hướng còn thiếu. Chưa cần tải thêm hàng nghìn câu rời. Đường dẫn máy thật và toàn bộ dữ liệu nằm trên ổ local chỉ định; trong Git chỉ có báo cáo, catalog metadata, schema và liên kết tài liệu. Không phát hành ảnh/pack ra cộng đồng trong đợt này.
