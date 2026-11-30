# DATA-RESEARCH-006 — từ điển Anh–Việt và Nhật–Việt

Ngày thực hiện: 2026-11-18, giờ Việt Nam. Người dùng yêu cầu tìm và tải cả hai từ điển ([D-035](../decisions/DECISIONS.md)). **Đã thực hiện:** tải đầy đủ hai file JSONL, lưu metadata/điều kiện nguồn, parse toàn bộ và kiểm tra SHA-256. **Chưa thực hiện:** tích hợp ứng dụng, đánh giá nghĩa song ngữ hoặc tạo pack đã duyệt.

## Nguồn và kết quả

Chọn bản trích xuất **Wiktionary tiếng Việt** do Kaikki phát hành. Ngôn ngữ đầu mục lần lượt là Anh/Nhật, phần giải nghĩa được biên soạn trên phiên bản Wiktionary tiếng Việt. Không lấy bộ English-Wiktionary có nghĩa tiếng Anh rồi gọi là Nhật–Việt; không tự dịch JMdict/Wordnet để giả làm từ điển đã có.

| Bộ tải | Nguồn tải và metadata | Dung lượng JSONL | Bản ghi / đầu mục khác nhau / nghĩa |
| --- | --- | ---: | --- |
| Anh–Việt | [Kaikki: Tiếng Anh](https://kaikki.org/viwiktionary/Ti%E1%BA%BFng%20Anh/index.html) | 114.882.953 byte | 133.547 / 119.291 / 190.917 |
| Nhật–Việt | [Kaikki: Tiếng Nhật](https://kaikki.org/viwiktionary/Ti%E1%BA%BFng%20Nh%E1%BA%ADt/index.html) | 20.363.317 byte | 12.479 / 11.859 / 13.612 |

Một đầu mục có thể có nhiều bản ghi từ loại/từ nguyên và nhiều nghĩa; không cộng các con số này thành số từ độc lập. Theo metadata nguồn, dump gốc ngày 2026-10-02 và extraction ngày 2026-11-03. Đã giữ snapshot index của từng ngôn ngữ và [metadata extraction](https://kaikki.org/viwiktionary/rawdata.html). Đây là file postprocessed được trang nguồn liên kết trực tiếp; Kaikki đánh dấu luồng postprocessed là deprecated, vì vậy không coi URL này là hợp đồng cập nhật lâu dài của ứng dụng.

Hai file từ điển cộng **135.246.270 byte**, khoảng **128,98 MiB**. Cả đợt có **8 file tải thành công / 135.427.392 byte**, gồm hai từ điển và sáu tài liệu metadata/license. [Catalog](research-006-catalog.jsonl) ghi URL, thời điểm UTC, HTTP status, byte count và hash, không chứa nội dung từ điển hoặc đường dẫn riêng của máy.

## Kiểm tra cấu trúc và hạn chế

- Tất cả các dòng của cả hai file parse được JSON UTF-8, có đầu mục không rỗng và danh sách senses; toàn bộ `lang_code` khớp `en` hoặc `ja` tương ứng.
- Cả 8 file tải đều được kiểm tra lại kích thước và SHA-256. Không tải audio hoặc ảnh được liên kết trong các bản ghi. Thông tin phát âm, cách viết, ruby, từ loại và ví dụ chỉ có khi nguồn cung cấp.
- Anh–Việt có 121 nghĩa không có gloss và 6 lượt lặp provider sense ID. Nhật–Việt có **3.622 nghĩa không có gloss** và 44 lượt lặp provider sense ID. Không dùng provider sense ID đơn lẻ làm khóa duy nhất hoặc coi thiếu gloss là dịch thành công.
- Nhật–Việt có 4.704 bản ghi tên riêng, 2.004 bản ghi romanization và 3.518 bản ghi từ loại unknown. Đây là **số bản ghi**, không phải các tập đầu mục chắc chắn tách rời. Vì vậy 11.859 đầu mục không đồng nghĩa 11.859 từ thông dụng đều có định nghĩa tiếng Việt đầy đủ.
- Khi chỉ yêu cầu có ít nhất một gloss không rỗng, còn 119.220 đầu mục Anh và 8.304 đầu mục Nhật. Nếu tiếp tục loại các bản ghi tên riêng/romanization/unknown/character/punctuation, phần Nhật còn 1.728 đầu mục khác nhau có gloss; đây là bộ tham khảo hạn chế, chưa đáp ứng một từ điển Nhật–Việt phổ thông lớn. Bộ lọc cấu trúc này không chứng minh nghĩa đúng hoặc bỏ hết nội dung kém chất lượng.
- Không có dòng JSONL trùng exact trong từng file. Cùng đầu mục/từ loại xuất hiện nhiều lần có thể biểu diễn từ nguyên/nhóm nghĩa khác nhau, chưa tự merge hoặc xóa.
- Đã tạo mẫu chuẩn hóa đầu tập và các đầu mục chọn trước, kèm line number, hash nguồn/hash dòng, URL mục từ và lịch sử đóng góp. Không tự gắn original-language provenance của truyện từ ngôn ngữ đầu mục từ điển.
- Đã đọc mẫu giải nghĩa cho nhóm từ như love/promise/brother/you và 字典/ありがとう/私/愛. Đây là kiểm tra mẫu bằng agent, không phải thẩm định toàn bộ từ điển. Xưng hô vẫn phải chọn theo người nói/người nghe và ngữ cảnh tác phẩm. Từ loại, diễn giải hoặc nội dung extraction có thể sai; không lấy số bản ghi làm thước đo chất lượng.

## Quyền và lưu trữ

Đã lưu snapshot [quyền tác giả Wiktionary tiếng Việt](https://vi.wiktionary.org/wiki/Wiktionary%3AQuy%E1%BB%81n_t%C3%A1c_gi%E1%BA%A3) và toàn văn CC BY-SA 4.0. Trang nguồn quy định ghi công và chia sẻ tương tự, có thể có ghi chú riêng theo mục; giữ nguồn/link lịch sử thay vì gán license của code MangaT cho dữ liệu bên ngoài. Kaikki cũng ghi nhận nguồn Wiktionary và điều kiện CC BY-SA/GFDL; không mặc định mọi thành phần được tái cấp phép đồng nhất hoặc mọi mục đều dùng được theo GFDL.

Toàn bộ dữ liệu nằm trong `MangaT-data/DATA-RESEARCH-006` trên ổ dữ liệu local, ngoài repo:

```text
raw/en-vi-wiktionary.jsonl       # toàn bộ bản tải, không sửa
raw/ja-vi-wiktionary.jsonl
evidence/                      # metadata, copyright, license
manifests/acquisitions.jsonl    # URL, HTTP, thời gian, byte count, SHA-256
manifests/files.jsonl           # inventory có hash
normalized/samples.jsonl        # mẫu ứng viên, không phải toàn bộ app DB
reports/validation.json
reports/spotchecks.json
tools/                         # công cụ one-off của đợt thu thập
```

Không thay đổi collector MangaDex, không tải thêm từ điển Trung/Hàn và không cài DB server. Dữ liệu được lưu với trạng thái **structural-screen-only**, `human_approved=false`; không có semantic benchmark hay pack công khai.
