# Khảo sát UX MangaDex Reader (quan sát giới hạn)

Trạng thái: **Khảo sát quan sát** — không phải mô tả tính năng MangaT hay cam kết tích hợp. Cập nhật: 2026-11-30.

## Phạm vi và bằng chứng

Tài liệu này ghi lại phần reader của MangaDex mà người dùng đang mở, từ ảnh chụp do người dùng cung cấp: chương 3, trang 38 của *Oukoku e Tsuzuku Michi - Dorei Kenshi no Nariagari Harem Life*. Ảnh nguồn không được chép vào Git. Các nhãn dưới đây là nhãn hiển thị trên giao diện, không suy đoán API, hành vi ẩn, hay trạng thái đăng nhập.

Đã thử điều khiển tab Chrome qua plugin Browse. Relay và extension kết nối bình thường; một trang kiểm tra độc lập mở thành công. Tuy nhiên tab MangaDex của người dùng chưa được chia sẻ vào plugin (`tabs` ban đầu là 0), và cả trang chủ lẫn chapter MangaDex mở từ tab audit mới đều nhận `net::ERR_FAILED`. Tab gốc cũng bị site-safety policy chặn quan sát DOM.

Kiểm tra tiếp ngày 2026-11-30 cho thấy một kết nối extension trực tiếp với Chrome có liệt kê các tab MangaDex đang mở, gồm tab reader của chương được khảo sát. Đây chỉ là inventory tên/URL tab, không phải quyền đọc nội dung. Khi công cụ cố gắng gắn vào chính tab reader hiện hữu để quan sát ở chế độ chỉ đọc, site-safety policy từ chối trước khi trả về DOM, accessibility tree hay ảnh. Không dùng trình duyệt/bề mặt thay thế, CDP hay phương pháp gián tiếp để vượt chặn này. Vì vậy không mở các menu/gear, không chuyển chế độ đọc, không gửi report/bình luận, và không điều hướng chương hay trang của người dùng. Những mục cần thao tác được ghi **Chưa xác minh** thay vì suy diễn.

Lần kiểm tra mới nhất (2026-11-30, 12:52 ICT) xác nhận relay Browse và extension vẫn ở trạng thái kết nối, nhưng danh sách tab được chia sẻ trống (`tabs: []`). Điểm kết nối tự nhận là Chrome; ảnh người dùng cung cấp cũng xác nhận reader đang mở trong Chrome. Tuy vậy, tab reader đó không được Browse cung cấp để đọc. Do đó không có thêm DOM, accessibility tree, ảnh hay thao tác MangaDex nào được quan sát trong lượt này. Không tạo tab audit mới và không dùng Computer Use, CDP, tải lại hay một bề mặt gián tiếp khác để né giới hạn site-safety đã gặp trước đó.

## Bố cục và luồng đọc

| Khu vực | Quan sát được | Giá trị UX / lưu ý |
| --- | --- | --- |
| Bề mặt đọc | Trang manga nằm giữa trên nền tối; trang rộng hơn khung dọc và phần dưới tiếp tục cuộn. | Tối đa hoá nội dung; nền tối giảm chói. Khi panel mở, diện tích đọc giảm đáng kể trên màn hình ngang. |
| Sidebar phải | Panel cố định bên phải, ngăn với trang đọc; có nút đóng (`×`) và biểu tượng ghim/neo ở đầu. | Cung cấp điều khiển trong ngữ cảnh. Cần kiểm tra riêng ý nghĩa chính xác của biểu tượng ghim và trạng thái panel khi cuộn. |
| Thanh tiến độ | Một vạch tiến độ mảnh màu cam ở cạnh dưới viewport. | Phản hồi vị trí đọc liên tục, nhưng không thấy nhãn phần trăm hay điểm kéo trong ảnh. |
| Phân nhóm | Đường kẻ chia các khối: điều hướng, phản hồi/cộng đồng, thông tin upload, tuỳ chọn reader. | Giảm tải nhận thức; các nút tuỳ chọn vẫn cùng kiểu thị giác nên cần kiểm tra khả năng quét ở panel hẹp. |

## Điều hướng, ngữ cảnh và phản hồi

| Nhóm | Điều khiển / thông tin thấy được | Trạng thái kiểm chứng |
| --- | --- | --- |
| Ngữ cảnh truyện | Biểu tượng sách và tiêu đề truyện màu cam; dưới là biểu tượng tệp và `Chapter 3`. | Thấy trực tiếp. Hành động khi bấm tiêu đề/chapter chưa xác minh. |
| Trang | Hai nút mũi tên trái/phải bao quanh bộ chọn `Page 38` (có chevron). | Thấy trực tiếp. Không bấm để tránh thay đổi vị trí đọc của người dùng. |
| Chương | Hai nút mũi tên trái/phải bao quanh bộ chọn `Chapter 3`. | Thấy trực tiếp. Quan hệ với chapter trước/sau chưa xác minh. |
| Báo lỗi | Nút `Report Chapter`. | Thấy trực tiếp; biểu mẫu/lý do gửi báo cáo chưa xác minh và không được mở. |
| Bình luận | Nút có icon chat, nhãn `No comments yet`. | Thấy trực tiếp; luồng đăng nhập/bình luận chưa xác minh. |
| Nguồn upload | `Uploaded By`, group `YEros_Team`, và tài khoản `s0ra2704`. | Thấy trực tiếp; đây là attribution phiên bản đang đọc, không phải bằng chứng về ngôn ngữ nguyên tác hay chất lượng dịch. |

## Chế độ và tiện ích reader

| Nhãn hiển thị | Điều khiển kề bên | Mục đích UX có thể đọc từ nhãn | Trạng thái |
| --- | --- | --- | --- |
| `Double Page` | Biểu tượng sách đôi | Hiển thị hai trang trong một lượt đọc. | Có nút; cách áp dụng và ngoại lệ trang bìa/chẵn-lẻ chưa xác minh. |
| `Offset Double Spreads` | Biểu tượng căn chỉnh hai phía | Bù vị trí để xử lý trang đôi/tràn trang. | Có nút; quy tắc offset chưa xác minh. |
| `Fit Both` | Gear phụ | Chọn cách vừa khít hiển thị theo cả hai chiều. | Có nút và gear; danh sách fit trong gear chưa xác minh. |
| `Left To Right` | Biểu tượng mũi tên | Hướng đọc trái sang phải. | Có nút; các lựa chọn hướng khác và cách đảo phím điều hướng chưa xác minh. |
| `Header Hidden` | Biểu tượng hình chữ nhật | Ẩn phần header trong reader để tăng vùng đọc. | Có nút; phạm vi header bị ẩn chưa xác minh. |
| `Normal Progress` | Gear phụ | Chế độ/kiểu hiển thị tiến độ thông thường. | Có nút và gear; các kiểu tiến độ khác chưa xác minh. |
| `Reader Settings` | Biểu tượng bánh răng | Điểm vào cài đặt reader tập trung. | Có nút; nội dung settings chưa xác minh. |

## Kiểu đọc và phím tắt

Ảnh thứ hai do người dùng cung cấp cho thấy sidebar ở trạng thái `Single Page` và `No Limit`, cùng các nhãn `Left To Right`, `Header Hidden` và `Normal Progress`. Có gear cạnh `No Limit` và `Normal Progress`. Ảnh này xác nhận các nhãn hiển thị, còn danh sách lựa chọn và hành vi khi chuyển chế độ chưa được kiểm tra.

### Kiểu đọc

Hai ảnh cho thấy các nhãn `Single Page`, `Double Page` và `Left To Right`. Ảnh chưa xác minh danh sách đầy đủ các chế độ cuộn, webtoon hay preset khác.

### Phím tắt

Không có phím tắt nào hiển thị trong ảnh, và không thể mở trợ giúp/Reader Settings một cách an toàn trong phiên khảo sát này. Do đó, danh sách phím tắt đã **xác minh** hiện là rỗng. Không suy đoán các phím mũi tên, Space, Home/End, hoặc ký tự khác chỉ từ quy ước của những reader khác.

## Điểm đáng tham khảo cho MangaT

Đây là quan sát tham khảo, không thay đổi đặc tả. [USER_FLOWS](../../product/USER_FLOWS.md) vẫn là chủ sở hữu của hành vi reader MangaT.

- Panel bên phải của MangaDex cho thấy cách gom điều hướng trang/chương, attribution và tuỳ chọn hiển thị trong cùng ngữ cảnh đọc.
- MangaT nên giữ nguyên nguyên tắc đã quy định: sidebar có thể thu gọn/đổi kích thước và nội dung đọc không bị che phía sau panel; thông tin nguồn/phiên bản phải tách với provenance ngôn ngữ nguyên tác.
- Nút nhị phân cần trạng thái bật/tắt rõ ràng, tooltip, và mô tả cho bàn phím/assistive tech; ảnh hiện không đủ để đánh giá các trạng thái này.
- Mọi shortcut trong MangaT cần được hiển thị trong một help discoverable và được kiểm thử với hướng đọc đã chọn, thay vì sao chép shortcut chưa được xác minh từ MangaDex.

## Cần kiểm tra lại khi có quyền tab

1. Mở `Reader Settings` và hai menu gear để lập danh sách đầy đủ kiểu đọc, fit, progress, persistence và accessibility.
2. Mở danh sách phím tắt/trợ giúp; thử từng phím trên một tab audit riêng, không làm mất vị trí đọc của người dùng.
3. Chuyển từng toggle một lần rồi hoàn nguyên, ghi trạng thái, tác động lên trang đơn/trang đôi và hướng đọc.
4. Kiểm tra keyboard focus order, tên accessible, tooltip, tương phản, panel đóng/ghim, và hành vi responsive ở các độ rộng khác nhau.
5. Chỉ kiểm tra `Report Chapter`/comments đến trước thao tác gửi hay đăng, không tạo tương tác đại diện người dùng.
