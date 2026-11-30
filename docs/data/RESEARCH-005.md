# DATA-RESEARCH-005 — dữ liệu tham khảo Nhật–Anh–Việt

Ngày thực hiện: 2026-11-18, giờ Việt Nam. **Đã thực hiện:** tải file thật, kiểm tra cấu trúc/hash và tái kiểm kê dữ liệu cũ ngoài Git. **Chưa thực hiện:** tích hợp DB/RAG ứng dụng, đánh giá nghĩa song ngữ, OCR hoặc benchmark dàn chữ. Phạm vi người dùng duyệt được ghi tại [D-034](../decisions/DECISIONS.md); [Sources](SOURCES.md#current-acquisition-scope) sở hữu quy tắc sử dụng.

## Tải mới và tái sử dụng

Đợt này có **19 lần tải thành công, 38.583.277 byte**, và 3 lần truy cập thất bại. Đây là dung lượng file tải, không phải kích thước toàn bộ dữ liệu đã giải nén. [Catalog](research-005-catalog.jsonl) chỉ chứa metadata nguồn/kết quả/hash, không chứa corpus hay đường dẫn riêng của máy.

| Nguồn | Kết quả kiểm tra thực tế | Phạm vi sử dụng |
| --- | --- | --- |
| [Open English Wordnet 2025](https://github.com/globalwordnet/english-wordnet/releases/tag/2025-edition) | Tải XML gzip 11.363.503 byte; parse 135.969 lexical entry và 107.519 synset; ID duy nhất theo loại | Từ điển Anh–Anh và quan hệ nghĩa, không phải Anh–Việt hay bộ phát âm |
| [JMnedict / EDRDG](https://www.edrdg.org/pub/Nihongo/) | Tải 12.448.666 byte; parse 743.690 entry, ID duy nhất | Tên riêng/cách đọc ứng viên; tên hư cấu vẫn cần bằng chứng tác phẩm |
| [KANJIDIC2 / EDRDG](https://www.edrdg.org/pub/Nihongo/kanjidic2.xml.gz) | Tải 1.488.576 byte; parse 13.108 ký tự, ID duy nhất | Thông tin và cách đọc kanji |
| JMdict_e từ 001 | Hash khớp manifest cũ; parse lại 219.135 entry | Dùng lại từ điển Nhật–Anh; không tải lại |
| [OPUS–Tatoeba Anh–Việt](https://opus.nlpl.eu/opusapi/?corpus=Tatoeba&source=en&target=vi&preprocessing=moses&version=latest) | Tải ZIP 294.498 byte và XML alignment; 9.846 cặp dòng | Câu song ngữ ứng viên, chưa phải ví dụ văn học đã biên tập |
| [OPUS–Tatoeba Anh–Nhật](https://opus.nlpl.eu/opusapi/?corpus=Tatoeba&source=en&target=ja&preprocessing=moses&version=latest) | Tải ZIP 6.292.598 byte và XML alignment; 220.271 cặp dòng | Giữ hai ngôn ngữ, không suy hướng dịch hoặc nguyên ngữ |
| OPUS–Tatoeba Nhật–Việt từ 001 | Hash ZIP cũ khớp; 1.730 cặp; tải XML alignment để kiểm tra trong đợt này | Không tính thành corpus mới độc lập |
| [AJKF Nhật](https://www.kendo.or.jp/knowledge/) và [giải thích iaido tiếng Anh](https://www.kendo.or.jp/en/knowledge/iaido-concept/) | Tải 2 snapshot HTML; tạo 3 concept draft về kendo, iaido, jodo có locator nguồn | Tham khảo thực tế; không phải DB văn hóa Nhật đầy đủ |
| [Manga109 public annotations](https://github.com/manga109/public-annotations/tree/fd20965a079c309deeb4f44bbed5d2ebabb2b493) | ZIP cố định commit, 4.146.899 byte, 230 file; 218 XML parse được, 6 CSV có 3.901 dòng dữ liệu | Có 61.465 phần tử onomatopoeia và 132.692 liên kết speaker-to-text; **không có ảnh** |
| Pepper&Carrot từ 002 | Hash khớp toàn bộ 511 entry inventory cũ | Dùng lại 35 trang truyện và SVG/transcript đã thu thập; chưa mở rộng tập mới |
| Aozora từ 001 | Hash mẫu XHTML cũ khớp | Giữ làm fixture Novel; không tải thêm Novel hàng loạt |

Open English Wordnet là bản tiếp tục phát triển từ Princeton WordNet. Đã lưu cả LICENSE của OEWN và WNDB_License của dữ liệu nền; giữ attribution cho cả hai. JMnedict/KANJIDIC2 đi kèm snapshot điều kiện EDRDG, gồm các ghi chú thành phần và cập nhật. README/LICENSE trong ZIP Tatoeba và các license riêng của annotation Manga109 được giữ ngoài Git. Snapshot AJKF chưa được xác minh quyền đóng gói thành pack công khai.

## Kiểm tra và giới hạn

- SHA-256 và kích thước khớp cho cả 19 file tải thành công. Gzip/XML được parse, ZIP được kiểm tra CRC; không giải nén theo đường dẫn do archive cung cấp.
- Ba corpus có số dòng hai phía bằng nhau, không có cặp rỗng. Anh–Nhật có **470 lượt cặp trùng exact ngoài lần xuất hiện đầu**; giữ raw và ghi cờ, chưa tuyên bố corpus đã được làm sạch. Nhật–Việt và Anh–Việt không có cặp trùng exact trong từng ZIP.
- Số link XML khớp số dòng từng corpus. Nhiều link là nhiều-segment, không tự gọi mọi cặp là 1:1. Ví dụ Anh–Việt có 9.555 link 1:1 và 291 link có cardinality khác. Chưa join contributor/ID về detailed export trong đợt này; nguồn và alignment provider không chứng minh fidelity hoặc hướng dịch.
- Chuẩn hóa **403 bản ghi mẫu**: 250 mẫu lexical/synset/name/kanji, 150 mẫu pair và 3 concept draft. Đây là mẫu đầu tập phục vụ nghiên cứu cấu trúc, không phải mẫu đại diện chất lượng hay toàn bộ dữ liệu đã nạp vào app. Original language giữ unknown nếu chưa có bằng chứng; concept paraphrase do agent tạo không được gọi là bản dịch đã biên tập.
- File lớn nhất được giới hạn 32 MiB, tối đa 3 kết nối, kiểm tra ổ dữ liệu đang mount và còn trên 40 GiB trước khi tải. Không tải model, cài DB server hay đổi tiến trình collector MangaDex.
- Inventory cuối đợt có 35 file / 39.042.096 byte, không tính chính file inventory. Dữ liệu cũ vẫn ở các task gốc; không sao chép lại toàn bộ thư viện.

## Truy cập thất bại và phần còn thiếu

1. Nichibunken YoukaiDB trả HTTP 403; không tải được bản ghi yêu quái và không đổi tuyến để vượt chặn.
2. Trang tải `www.manga109.org` lỗi chứng chỉ không khớp hostname; hostname không có `www` lỗi DNS. Giữ kiểm tra TLS. Chưa lấy ảnh, chưa gửi đơn đăng ký hoặc tự nhận đã được cấp quyền Manga109. Annotation công khai không thay thế ảnh hoặc annotation cơ sở còn thiếu.
3. Chưa có từ điển Anh–Việt được bổ sung. Từ điển Trung/Hàn hiện có được giữ nguyên và không tải thêm trong đợt này.
4. Chưa thu được bộ ví dụ văn học Nhật–Anh–Việt đã thẩm định đầy đủ. Corpus câu rời và bản dịch cộng đồng là ứng viên để đối chiếu, không được tự gắn human-approved.

MangaDex tiếng Việt có thể cung cấp ví dụ cách xuống dòng, đặt chữ và giữ nhấn mạnh, cũng như cặp dịch có ngữ cảnh khi đối chiếu đúng nguồn. Muốn dùng làm đáp án kiểm thử cần xác minh cùng trang/vùng thoại, text đúng, không thiếu chữ, độ đọc được và trạng thái review. Một bản dàn chữ đã xuất bản là một cách giải quyết có thể tham khảo, chưa phải bố cục tối ưu duy nhất hoặc đáp án chuẩn cho mọi kích thước/font.

Tất cả raw, normalized, evidence, acquisition manifest, inventory và công cụ one-off nằm trong thư mục `MangaT-data/DATA-RESEARCH-005` ngoài repo. Không có human approval cho nội dung, benchmark hoặc pack công khai. Phê duyệt của người dùng trong đợt này là **duyệt nguồn/phạm vi thu thập**.
