# Báo cáo thí nghiệm dịch EN→VI: style bible và kế hoạch dịch tiếp / dịch từ đầu

Ngày: 2026-11-30. Trạng thái: **thí nghiệm nhỏ, chưa phải kết luận chắc chắn**. Chưa có gì ở đây là **Implemented** trong app. Tài liệu không chép nguyên văn truyện hay bản dịch; chỉ có số liệu và vài thuật ngữ ngắn làm ví dụ.

Bộ truyện thử: *Road to Kingdom* (cặp EN–VI trên MangaDex). Dữ liệu thử nghiệm có 41 chương có cả bản EN và VI, nằm ngoài Git.

## 1. Câu hỏi

Nếu dịch tiếp một bộ đã có chương trước, thì đưa thêm **style bible** (tên riêng, thuật ngữ, xưng hô, quy ước, giọng) dựng từ các chương trước có giúp bản dịch tốt hơn không, và giúp ở đâu?

## 2. Thiết kế

- **Nhánh A**: dịch có style bible, dựng từ ghi chú của các chương đứng trước chương mục tiêu. Có thêm hai chương mẫu liền trước.
- **Nhánh C** (đối chứng): cùng model, cùng chương, không có bible và không có chương mẫu.
- Chỉ dùng chương đứng **trước** chương mục tiêu để chống spoiler. Script thử có `assert` chặn rò rỉ.
- Bản VI của người dịch dùng để chấm giọng và quy ước, không dùng làm đáp án.
- Thang 0–2 cho ba tiêu chí: nghĩa; thuật ngữ, tên riêng, xưng hô; giọng văn.
- Mỗi nhánh chạy **một lần**.

## 3. Kết quả

### 3.1 Chương 52 (112 ô được chấm, bỏ 4 ô credit/quảng cáo)

Nguồn: bảng điểm từng ô do người chấm là model, đọc có nhãn nhánh. **Không mù.**

| Tiêu chí | A (có bible) | C (đối chứng) | A − C |
|---|---|---|---|
| Nghĩa | 1,973 | 1,938 | +0,036 |
| Thuật ngữ, tên, xưng hô | 1,946 | 1,777 | +0,170 |
| Giọng văn | 1,964 | 1,848 | +0,116 |
| Trung bình | 1,961 | 1,854 | +0,107 |

- 78 ô hòa, A hơn ở 29 ô, C hơn ở 5 ô.
- Lỗi nặng: A 1, C 10. Lỗi xưng hô: A 3, C 10. Lỗi nhẹ: A 4, C 11.
- Lỗi nặng của C: giữ nguyên tên đơn vị và tiếng kêu bằng chữ Latin (6 ô), và dịch trang credit/quảng cáo của nhóm dịch (4 ô). A để trống các trang này theo quy tắc trong bible.
- Không thấy bịa tên hay nội dung ở cả hai nhánh.

**Lỗi chung của hai nhánh (bible không sửa được):** tên một nhân vật khác giữa bản EN và bản VI; người nghe là một con ngựa nên xưng hô bị chọn sai (từ câu EN không thể biết); một câu EN bị méo nghĩa. Lỗi thứ hai chỉ tránh được khi có thêm ngữ cảnh hình ảnh hoặc cốt truyện.

### 3.2 Ba chương bổ sung (473 dòng)

**Số liệu lấy từ báo cáo của subagent chạy thí nghiệm; chưa được kiểm lại độc lập từng dòng.** Chấm mù bằng ba bộ chấm với nhãn X/Y ngẫu nhiên, khóa nhãn giữ riêng đến khi chấm xong. Số chương dùng trong script là 41, 43, 44; chưa đối chiếu với số chương công bố trên MangaDex.

| Tiêu chí (điểm thô, tối đa 946 mỗi tiêu chí) | A | C |
|---|---|---|
| Nghĩa | 936 | 922 |
| Tên riêng, thuật ngữ, xưng hô | 932 | 747 |
| Giọng văn | 942 | 884 |
| Tổng (tối đa 2838) | 2810 (99,0%) | 2553 (90,0%) |

- Số dòng hơn nhau: A hơn 155, C hơn 8, bằng nhau 310.
- Sai tên: A 0, C 53. Sai xưng hô: A 6, C 40. Giữ nguyên từ ngoại ngữ: A 0, C 5. Lỗi nặng: mỗi nhánh 1.
- A vẫn có lỗi nghĩa thật (một tiếng "Stop" bị dịch thành tiếng hôn).

### 3.3 Kết luận thận trọng

- Trên bốn chương, style bible giúp rõ nhất ở **độ nhất quán**: tên riêng, cấp đơn vị, xưng hô, tiếng kêu, bỏ trang credit. Ở **đúng nghĩa** hai nhánh gần như ngang nhau.
- Chênh lệch ở tiêu chí tên/thuật ngữ **một phần do cách đo**: tiêu chí này chấm theo chính bible mà nhánh A được dùng.
- Chưa tách được tác dụng của bible với tác dụng của hai chương mẫu, vì nhánh A có cả hai.

## 4. Giới hạn

1. Một bộ truyện, mỗi nhánh một lần chạy; không biết độ biến thiên giữa các lần.
2. Chương 52 chấm không mù; ba chương sau chấm mù nhưng bộ chấm có thể cùng họ model với bộ dịch, và nhãn X/Y che nhãn chứ không che phong cách.
3. Khoảng 65% dòng hòa ở 2/2/2 nên thang bị chạm trần.
4. Bản VI của người dịch không phải đáp án tuyệt đối (có thông tin ngoài bản EN, có chỗ khác nội dung).
5. Không so từng byte script gọi model giữa hai lần thí nghiệm.
6. Chưa thí nghiệm: chỉ bible, chỉ chương mẫu, truy hồi RAG qua kho vector, bộ truyện khác, cặp ngôn ngữ khác.

## 5. Chi phí token (chương 52, 116 dòng)

| Bước | Token vào | Token ra |
|---|---|---|
| 8 lần tạo ghi chú theo đoạn chương trước | 178.947 | 46.530 |
| Dựng bible | 24.136 | 5.355 |
| Dịch nhánh A | 9.875 | 3.031 |
| **Tổng nhánh A** | **212.958** | **54.916** |
| Dịch nhánh C | 1.276 | 1.973 |

Chi phí nằm gần như hoàn toàn ở bước dựng ghi chú và bible. Nếu lưu lại và cập nhật dần theo chương thì chi phí mỗi chương mới giảm mạnh; **mức giảm chưa được đo**.

## 6. Nếu dịch tiếp một bộ đã có chương trước

Dùng khi đã có bản VI (hoặc bản dịch đã duyệt) của các chương đứng trước.

1. **Chọn chương mục tiêu N.** Chỉ cho vào ngữ cảnh các chương có số nhỏ hơn N, không có ngoại lệ, kể cả bản VI tham khảo của chính chương N.
2. **Dựng ghi chú** cho các chương đã có cặp EN–VI: xưng hô theo cặp người nói → người nghe, tên riêng và bí danh, thuật ngữ, quy ước (ví dụ viết hoa khi hô), tiếng kêu, cách xử lý trang credit/quảng cáo. Mỗi ghi chú có chương xuất xứ và trích dẫn kiểm được trong nguồn.
3. **Gộp thành style bible** (khoảng 15–17 nghìn ký tự trong thí nghiệm). Cần người duyệt các mục xưng hô và tên riêng, vì lỗi ở đây sẽ lan sang mọi chương sau.
4. **Đưa vào prompt dịch** bible, hai chương mẫu liền trước, và nhãn trang trong lô.
5. **Hậu kiểm tự động**: tên lạ viết bằng chữ Latin còn sót, tiếng kêu chưa dịch, dòng credit, xưng hô trái bible.
6. **Người duyệt** các dòng có cờ, nhất là ngữ cảnh hình ảnh (ai nói với ai). Đây là lỗi bible không sửa được.
7. **Sau khi duyệt**, cập nhật bible bằng ghi chú của chương N, rồi mới sang chương N+1.

**Việc cần làm trong app trước khi tin kết quả** (theo P0 trong [pipeline continuation](translation-continuation-pipeline.md)): sửa kiểm tra quote để không nhận quote nằm trong bản dịch máy; gắn nhãn nguồn gốc cho bộ nhớ (người / OCR đã kiểm / máy sinh); chạy một vòng `publish_chapter` thật.

## 7. Nếu dịch từ đầu (chưa có chương trước)

**Chưa có thí nghiệm nào cho trường hợp này.** Phần dưới là đề xuất dựa trên những gì đã thấy, không phải kết quả đo.

1. **Chương 1–3**: dịch có người duyệt kỹ. Đây là lúc xưng hô và tên riêng được chốt, và không có bản tham khảo để đối chiếu.
2. **Dựng bible khởi đầu** từ bản EN của các chương đó: danh sách tên riêng với một cách viết chuẩn (chính tả khác nhau giữa các bản là rủi ro đã ghi nhận), cấp bậc, thuật ngữ, quy tắc tiếng kêu, quy tắc credit. Chỉ nhận mục đã được người xác nhận.
3. **Từng chương một**: dịch → hậu kiểm → người duyệt → cập nhật bible → chương sau. Không dịch song song nhiều chương trước khi bible ổn định, vì sai ở đầu sẽ nhân lên.
4. **Xưng hô** khó nhất khi không có bản VI: bản EN không cho biết người nghe là ai, thứ bậc ra sao. Cần ngữ cảnh hình ảnh hoặc người đọc hiểu truyện cho các cặp nhân vật chính.
5. **Nếu sau này có bản VI** của một số chương, dùng nó để kiểm lại bible, không dùng làm nguồn chép lại.

## 8. Việc nên làm tiếp, theo thứ tự

- Chạy thêm hai nhánh đối chứng: chỉ bible, chỉ chương mẫu, để biết thành phần nào có tác dụng.
- Lặp trên một bộ truyện khác và với một lần chạy thứ hai để đo độ biến thiên.
- Đo chi phí khi tái dùng bible giữa các chương.
- Kiểm tra nhánh truy hồi qua kho vector (chưa chạy; thư mục kết quả trống).
- Đưa bước hậu kiểm tự động vào pipeline.
