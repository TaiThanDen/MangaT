# Báo cáo khu vực và kế hoạch điều phối

Cập nhật: 2026-11-30. Đây là mục lục các báo cáo khảo sát theo khu vực và bảng điều phối workstream. Nó không thay đổi quyết định sản phẩm. Trạng thái yêu cầu và đề xuất do [decision register](../../decisions/DECISIONS.md) sở hữu. Bằng chứng đánh giá do [EVALUATION](../../quality/EVALUATION.md) sở hữu. Hiện trạng tổng thể do [STATUS](../STATUS.md) sở hữu.

Nhãn dùng trong tài liệu này: **Prototype** (có mã trong checkout `runtime/` riêng, có bằng chứng cục bộ một phần, chưa đạt nghiệm thu), **Proposed**, **Open**. Không có mục nào là Implemented.

Các báo cáo khu vực là ghi chú rà soát tại một thời điểm. Chúng mô tả hiện trạng prototype, không phải cam kết sản phẩm. Phần lớn được tạo bằng đọc mã tĩnh, nên số dòng và tên hàm có thể lệch sau các commit mới.

## Mục lục báo cáo

| Khu vực | Báo cáo | Nội dung chính | Trạng thái báo cáo |
| --- | --- | --- | --- |
| App desktop Qt: thư viện, reader, dịch, editor, cài đặt | [desktop-app-reader](desktop-app-reader.md) | Tách phần mã gốc của fork với phần MangaT thêm; yêu cầu nào đã có prototype | Có; đọc mã tĩnh, không chạy app. Phần thay đổi chưa commit không được đọc kỹ |
| Trình duyệt: extension Chrome và native host | [extension-native-host](extension-native-host.md) | Luồng từ MangaDex đến app; rủi ro và việc còn thiếu (D-020, D-038) | Có; đọc mã và tài liệu, không chạy extension |
| UX MangaDex Reader (ảnh người dùng) | [mangadex-reader-ux-survey](mangadex-reader-ux-survey.md) | Bố cục, điều khiển sidebar thấy được, giới hạn kiểm chứng, hạng mục cần khảo sát lại | Có; khảo sát quan sát giới hạn, không thực hiện thao tác trên MangaDex |
| Luồng chapter continuation | [translation-continuation-pipeline](translation-continuation-pipeline.md) | Sơ đồ luồng hai link, so sánh trang, OCR rút ngữ cảnh, bộ nhớ chương | Có; một số phần chỉ dò bằng grep và được ghi "chưa xác minh" |
| Thí nghiệm dịch EN→VI: style bible, kế hoạch dịch tiếp / dịch từ đầu | [translation-experiment-report](translation-experiment-report.md) | Điểm A (có bible) so với C (đối chứng) trên 4 chương; chi phí token; quy trình đề xuất | Có; một bộ truyện, mỗi nhánh một lần chạy. Số liệu ba chương sau lấy từ báo cáo subagent, chưa kiểm lại từng dòng |
| Dữ liệu nghiên cứu và script | [research-data-and-scripts](research-data-and-scripts.md) | Các tiện ích thu thập, xử lý, OCR và kho nghiên cứu ngoài Git | Có |
| Lưu trữ DB, embedding và RAG | [storage-db-embedding-rag](storage-db-embedding-rag.md) | DB nào thuộc app, DB nào chỉ nghiên cứu; cấu hình đường dẫn | Có; kiểm tra chỉ đọc |
| QA đã chạy, mâu thuẫn tài liệu, tiêu chí nghiệm thu | [qa-and-doc-gaps](qa-and-doc-gaps.md) | Bảng các lần QA, 21 mâu thuẫn tài liệu, tiêu chí G1–G10 (đề xuất) | Có; là nguồn của đợt sửa tài liệu ngày 2026-11-30 |

Các báo cáo triển khai `impl-*.md` đang được các agent khác ghi vào thư mục này. Chúng chưa có tại thời điểm viết mục lục, nên chưa được liên kết. Khi chúng xuất hiện, chủ sở hữu từng file thêm dòng vào bảng trên. Người sửa mục lục không ghi đè các file đó.

## Kế hoạch điều phối

Bảng này ghi workstream, chủ sở hữu file và trạng thái. "Chủ sở hữu" là phạm vi file một agent hoặc người được phép sửa trong đợt này, không phải cam kết giao hàng. Trạng thái phản ánh nhãn bằng chứng, không phải ngày hoàn thành.

| Workstream | Chủ sở hữu file | Nhãn trạng thái | Ghi chú |
| --- | --- | --- | --- |
| Đồng bộ tài liệu theo hiện trạng | Các file `docs/` được liệt kê trong bản sửa này và `docs/work/areas/README.md` | Đã sửa trong đợt này; chưa có người dùng duyệt | Gồm ROADMAP, STATUS, REQUIREMENTS, OVERVIEW (product và architecture), TECHNOLOGY, DATA_MODEL, EVALUATION, DECISIONS, docs/README |
| Khảo sát khu vực (báo cáo ở bảng mục lục) | Từng báo cáo thuộc agent đã viết nó | Hoàn tất một lượt; chỉ đọc | Không sửa chéo giữa các báo cáo |
| Triển khai runtime (`impl-*.md`) | Các agent triển khai; chỉ ghi `docs/work/areas/impl-*.md` và mã trong `runtime/` | Đang làm; chưa kiểm chứng ở đây | Mục lục này không mô tả kết quả của chúng |
| Mã `runtime/` và `scripts/` | Không thuộc đợt sửa tài liệu này | Prototype (checkout riêng, Git của repo này không theo dõi) | Cách quản lý checkout là O-011 (Open) |
| QA có kiểm soát và manifest chuẩn | Chưa giao | Proposed (QA-001) | Cần cùng translator, chương xác nhận đã đóng băng, thử resume sau HTTP 429 |
| Ngưỡng pilot G1–G10 | Người dùng quyết định | Open (O-007) | Các ngưỡng trong báo cáo QA chỉ là đề xuất ban đầu |

## Việc còn mở sau đợt sửa tài liệu

- Người dùng duyệt các nhãn Prototype mới thêm vào [decision register](../../decisions/DECISIONS.md). Trạng thái các quyết định của người dùng không bị đổi.
- Quyết định O-011: checkout `runtime/` là submodule, tham chiếu cố định hay thư mục bỏ qua, rồi cập nhật `.gitignore` và `AGENTS.md` cho khớp. `AGENTS.md` và `docs/data/` nằm ngoài danh sách file của đợt này nên chưa được sửa.
- `TRANSLATION.md` còn dùng thuật ngữ "proposed" cho cả phần đã có prototype (mâu thuẫn số 6 và 17 trong [qa-and-doc-gaps](qa-and-doc-gaps.md)). File này không thuộc danh sách sửa nên giữ nguyên.
- Các số liệu QA đọc từ thư mục `qa-output/` cục bộ không vào Git, nên chưa tái kiểm tra được từ repo này.
