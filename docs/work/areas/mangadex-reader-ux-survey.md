# Khảo sát UX MangaDex Reader

Trạng thái: **Khảo sát quan sát và tương tác có giới hạn** — không phải mô tả tính năng MangaT hay cam kết tích hợp. Cập nhật: 2026-12-02.

## Phạm vi và bằng chứng

Báo cáo tổng hợp từ hai nguồn bằng chứng:

1. **Ảnh chụp người dùng cung cấp (2026-11-30):** reader desktop ở chương 3, trang 1 và trang 38 của *Oukoku e Tsuzuku Michi - Dorei Kenshi no Nariagari Harem Life* (attribution hiển thị: `YEros_Team`, `s0ra2704`). Ảnh nguồn giữ ngoài Git.
2. **Quan sát và tương tác trực tiếp qua trình duyệt (2026-12-02):** mở chương 69 (22 trang) của *Slime Seijo* tại URL công khai của reader (`https://mangadex.org/chapter/97bb0656-3bcd-4602-a6f1-b9b406e7a22e`, attribution hiển thị: `ToruScans`, `katthekat`). Trong phiên này đã:
   - Mở `Reader Settings` và đọc đầy đủ 4 tab: `Page Layout`, `Image fit`, `Keybinds`, `Behaviors`.
   - Bấm bánh răng phụ cạnh `Fit Both` và `Normal Progress`.
   - Bấm xoay vòng các nút chế độ hiển thị trang, fit, hướng đọc, header và thanh tiến độ; kiểm tra nút đóng/mở sidebar (`M` / `Open sidebar`).
   - Thử điều hướng trang bằng phím `ArrowRight`, `ArrowLeft`, nhảy trực tiếp tới trang `/22`, bấm `I`, `M` và hoàn nguyên về trang 1.
   - Không mở hoặc gửi `Report Chapter`, không đăng bình luận (`Add a comment...`).

Phân mức bằng chứng áp dụng xuyên suốt báo cáo:
- **Thấy trên giao diện:** nhãn, nút hoặc cấu trúc hiển thị trong UI/modal nhưng chưa bấm hoặc chưa quan sát thay đổi trạng thái.
- **Đã quan sát hành vi:** đã bấm nút, nhấn phím hoặc chuyển URL và ghi nhận phản hồi thực tế của reader.
- **Chưa xác minh:** chưa có thao tác kiểm chứng trực tiếp (như hành vi cuộn của `Long Strip` / `Wide Strip`, thao tác kéo thanh tiến độ, hoặc phím tắt chưa bấm thử).

## 1. Bố cục reader

| Khu vực | Nhãn / thành phần trên UI | Giải thích và hành vi quan sát | Mức kiểm chứng |
| --- | --- | --- | --- |
| Vùng đọc (Reading surface) | Bề mặt hiển thị trang truyện ở giữa trên nền tối | Tối đa hoá diện tích trang; `Reader Background Color` hỗ trợ `Use Theme`, `White`, `Black`. | Đã quan sát hành vi (nền tối mặc định) / Thấy trên giao diện (tuỳ chọn màu nền) |
| Sidebar phải | Panel bên phải (`#reader-menu-attach`) | Gom nhóm điều hướng trang/chương, bình luận/báo lỗi, thông tin upload và các nút chuyển nhanh chế độ reader. | Đã quan sát hành vi |
| Đóng và ghim sidebar | Nút đóng (`×`), biểu tượng ghim ở đầu sidebar, nút `Open sidebar` | Khi nhấn phím `M`, sidebar đóng lại và có nút `Open sidebar` để mở lại; nhấn `M` lần nữa mở lại sidebar. Trong `Reader Settings` → `Page Layout` có tuỳ chọn `Show menu button when the menu is pinned and the header is hidden`. | Đã quan sát hành vi (`M`, `Open sidebar`) / Thấy trên giao diện (nút ghim và tuỳ chọn pin) |
| Header | `Header Hidden` / `Header Shown` | Nút trong sidebar và trong `Reader Settings` → `Page Layout` (`Header Visibility`) chuyển qua lại giữa ẩn và hiện header phía trên vùng đọc. Phạm vi cụ thể của header khi bật `Header Shown` trên màn hình đọc chưa chụp đối chiếu. | Đã quan sát hành vi (chuyển nhãn) / Chưa xác minh (bố cục chi tiết khi `Header Shown`) |
| Thanh tiến độ | `Normal Progress`, `Progress Lightbar`, `Progress Hidden` | Mặc định là một vạch tiến độ mảnh màu cam (`Progress Size: 4 pixels`) ở cạnh dưới (`Bottom`); có thể đặt ở `Bottom`, `Left`, `Right` và bật `Show page number when progress bar is hidden`. | Đã quan sát hành vi (vạch cam dưới đáy và chu kỳ chuyển chế độ) / Chưa xác minh (tương tác kéo/bấm trực tiếp trên thanh tiến độ) |

## 2. Điều hướng

| Chức năng | Nhãn / thành phần trên UI | Giải thích và hành vi quan sát | Mức kiểm chứng |
| --- | --- | --- | --- |
| Chọn trang | Bộ chọn `Page` (kèm mũi tên trái/phải và danh sách trang `1`–`22`) | Hiển thị danh sách đầy đủ số trang của chương (đếm được 22 mục trong chương 69). | Thấy trên giao diện / Đã quan sát hành vi (chuyển trang 1 ↔ 2) |
| Chọn chương | Bộ chọn `Chapter <số>` (kèm mũi tên trái/phải và danh sách chương nhóm theo `Volume`) | Hiển thị danh sách chương chia theo tập (ví dụ `Volume 1`, `Chapter 69` → `Chapter 1`). | Thấy trên giao diện |
| Chuyển trang trước/sau | Nút mũi tên trái/phải, `ArrowRight` / `ArrowLeft`, `Turn pages by tapping` (`Directional` / `Always turn forward` / `Never`), `Turn pages by scrolling` (`Disabled` / `Mouse wheel` / `Keyboard` / `Both`) | Trong chế độ `Single Page` + `Left To Right`, nhấn `ArrowRight` chuyển từ trang 1 sang trang 2; nhấn `ArrowLeft` quay lại trang 1. | Đã quan sát hành vi (phím mũi tên) / Thấy trên giao diện (tap và scroll) |
| Nhảy trực tiếp | URL `/chapter/<id>/<số_trang>` và danh sách `Page` | Truy cập thẳng `/chapter/<id>/22` mở đúng trang 22 (`22 \| Chapter 69 - Slime Seijo - MangaDex`). | Đã quan sát hành vi |
| Hành vi ở đầu/cuối chương | `Automatically advance chapter on last page` (`Disabled` / `Enabled`) | Khi tuỳ chọn ở trạng thái mặc định `Disabled`, nhấn `ArrowRight` tại trang cuối (`22/22`) giữ nguyên tại trang `22`, không tự nhảy sang chương kế tiếp. Hành vi ở trang 1 khi lùi hoặc khi bật `Enabled` chưa thử. | Đã quan sát hành vi (ở trang cuối với `Disabled`) / Chưa xác minh (trang 1 và trạng thái `Enabled`) |
| Giữ vị trí đọc | `Reader history mode` (`Page URL and title won't update` / `Page URL and title both update` / `Page URL and title update, and browser buttons work`) | Mặc định URL và tiêu đề tab cập nhật theo số trang (`1 \| Chapter 69...` → `2 \| Chapter 69...`), giúp reload hoặc nút Back/Forward giữ đúng trang đang đọc. Việc giữ đúng vị trí cuộn khi đổi giữa `Single Page` và `Long Strip` chưa kiểm tra. | Đã quan sát hành vi (cập nhật URL/title) / Chưa xác minh (giữ vị trí khi đổi chế độ cuộn) |

## 3. Kiểu đọc và hiển thị

### Kiểu hiển thị trang (`Page Display Style`)

Bấm nút chế độ trang trong sidebar xoay vòng theo thứ tự 4 giá trị:

1. `Single Page` — hiển thị từng trang đơn.
2. `Double Page` — hiển thị hai trang cạnh nhau.
3. `Long Strip` — chế độ cuộn dọc liên tục (webtoon/strip).
4. `Wide Strip` — chế độ cuộn ngang liên tục.

### Tùy chọn phụ thuộc chế độ

| Nhãn trên UI | Xuất hiện / có tác dụng khi nào | Giải thích | Mức kiểm chứng |
| --- | --- | --- | --- |
| `Offset Double Spreads` | Chỉ xuất hiện trong sidebar khi `Double Page` đang được chọn; biến mất khi chuyển sang `Single Page`, `Long Strip` hoặc `Wide Strip`. | Bù lệch 1 trang để ghép đúng các trang đôi/tràn trang. Quy tắc trang bìa/chẵn-lẻ cụ thể chưa kiểm tra bằng ảnh từng cặp trang. | Đã quan sát hành vi (ẩn/hiện theo `Double Page`) / Chưa xác minh (quy tắc ghép cặp trang) |
| `Left To Right` / `Right To Left` (`Reading Direction`) | Chuyển đổi hai chiều trong sidebar và `Page Layout`. | Đổi hướng lật trang và thứ tự hiển thị trang đôi. Tác động cụ thể lên phím mũi tên khi ở `Right To Left` chưa thử trực tiếp. | Đã quan sát hành vi (chuyển nhãn) / Chưa xác minh (đảo phím mũi tên) |
| `Fit Both` / `No Limit` / `Fit Width` / `Fit Height` | Nút trên sidebar xoay vòng 4 preset theo thứ tự: `Fit Both` → `No Limit` → `Fit Width` → `Fit Height` → `Fit Both`. | Chọn cách co giãn trang theo khung nhìn. | Đã quan sát hành vi |
| Tab `Image fit` (`Image Sizing`) | Mở từ `Reader Settings` hoặc bánh răng cạnh mục fit; gồm `Contain to width`, `Contain to height`, `Stretch small pages`, `Limit max width`, `Limit max height`. | Cho phép tinh chỉnh chi tiết thay cho 4 preset xoay vòng ngoài sidebar. | Thấy trên giao diện |
| `Auto scroll up on image fit` (`Width` / `Height` / `None`), `Reset Locks`, `Auto scroll offset`, `Reset Offset` | Nằm trong `Reader Settings` → `Behaviors`. | Tự động cuộn lên đầu trang khi chuyển trang theo chế độ fit đang chọn. | Thấy trên giao diện |

## 4. Tiện ích và cài đặt

### Menu bánh răng phụ và `Reader Settings`

- **Bánh răng cạnh nút fit (`Fit Both` / `No Limit` / ...):** mở thẳng hộp thoại `Reader Settings` tại tab `Image fit`. *(Đã quan sát hành vi)*
- **Bánh răng cạnh nút tiến độ (`Normal Progress` / ...):** mở thẳng hộp thoại `Reader Settings` tại tab `Page Layout` (nơi chứa `Progress Bar Style`, `Progress Bar Position`, `Progress Size: 4 pixels`). *(Đã quan sát hành vi)*
- **Nút `Reader Settings`:** mở hộp thoại cài đặt gồm 4 tab:
  1. `Page Layout`: `Page Display Style`, `Reading Direction`, `Header Visibility`, `Progress Bar Style`, `Progress Bar Position`, `Progress Size`, `Cursor action hints` (`None`, `Overlay`, `Cursor`), `Reader extras` (`Show menu button when the menu is pinned and the header is hidden`, `Show page number when progress bar is hidden`, `Greyscale pages`, `Dim pages`), `Reader Background Color` (`Use Theme`, `White`, `Black`). *(Thấy trên giao diện)*
  2. `Image fit`: `Image Sizing` (`Contain to width`, `Contain to height`, `Stretch small pages`, `Limit max width`, `Limit max height`). *(Thấy trên giao diện)*
  3. `Keybinds`: danh sách phím tắt kèm nút thêm/xoá từng phím, nút đặt lại từng hành động và `Reset All to Default Values`. *(Thấy trên giao diện)*
  4. `Behaviors`: `Automatically advance chapter on last page`, `Reader history mode`, `Turn pages by tapping`, `Turn pages by scrolling`, `Double click to toggle fullscreen`, `Auto scroll up on image fit`, `Auto scroll offset`. *(Thấy trên giao diện)*

### Ngữ cảnh, cộng đồng và phản hồi trong sidebar

| Nhãn trên UI | Giải thích | Mức kiểm chứng |
| --- | --- | --- |
| Tiêu đề truyện + `Chapter <số>` | Hiển thị tên truyện và chương hiện tại ở đầu khối điều hướng. | Thấy trên giao diện |
| `Uploaded By` | Hiển thị nhóm dịch (ví dụ `YEros_Team`, `ToruScans`) và tài khoản đăng tải (ví dụ `s0ra2704`, `katthekat`). Đây là attribution phiên bản đang đọc, không phải ngôn ngữ nguyên tác. | Thấy trên giao diện |
| `No comments yet` / `Add a comment...` | Mở khu vực bình luận của chương (`No comments`). Chưa thử gửi bình luận. | Thấy trên giao diện |
| `Report Chapter` | Nút báo lỗi chương. Không mở biểu mẫu hoặc gửi báo cáo trong quá trình khảo sát. | Thấy trên giao diện |

## 5. Phím tắt

Nguồn: `Reader Settings` → tab `Keybinds` (quan sát trực tiếp ngày 2026-12-02). Ghi chú trên UI cho biết mỗi phím chỉ gán được cho một hành động, có thể bấm vào phím để xoá, nhấn `Escape` để huỷ khi đang gán phím mới.

| Phím | Hành động (nhãn UI) | Chế độ áp dụng (theo ngữ cảnh UI) | Bằng chứng |
| --- | --- | --- | --- |
| `M` | `Toggle menu` | Mọi chế độ reader | Đã quan sát hành vi (đóng và mở lại sidebar) |
| `Right Arrow` | `Turn page right` | Chế độ phân trang (`Single Page` / `Double Page`) | Đã quan sát hành vi (trang 1 → trang 2 ở `Single Page` + `Left To Right`) |
| `D`, `Num 6` | `Turn page right` | Chế độ phân trang | Hiển thị trong UI, chưa thử |
| `Left Arrow` | `Turn page left` | Chế độ phân trang (`Single Page` / `Double Page`) | Đã quan sát hành vi (trang 2 → trang 1 ở `Single Page` + `Left To Right`) |
| `A`, `Num 4` | `Turn page left` | Chế độ phân trang | Hiển thị trong UI, chưa thử |
| `W`, `Num 8` | `Scroll up` | Vùng đọc có thanh cuộn (ví dụ `Long Strip` / ảnh cao hơn khung) | Hiển thị trong UI, chưa thử |
| `S`, `Num 2` | `Scroll down` | Vùng đọc có thanh cuộn | Hiển thị trong UI, chưa thử |
| `Period` (`.`) | `Chapter forward` | Mọi chế độ reader | Hiển thị trong UI, chưa thử |
| `Comma` (`,`) | `Chapter backward` | Mọi chế độ reader | Hiển thị trong UI, chưa thử |
| `F` | `Toggle immersive mode` | Mọi chế độ reader | Hiển thị trong UI, chưa thử |
| `I` | `Cycle image fit mode` | Mọi chế độ reader | Đã quan sát hành vi (`Fit Both` → `No Limit` → `Fit Width` → `Fit Height`) |
| `O` | `Offset Double Spreads` | Chỉ có tác dụng khi bật `Double Page` | Hiển thị trong UI, chưa thử |

## 6. Điểm tham khảo cho MangaT

Đây là các gợi ý tham khảo cho luồng đọc thường ngày của MangaT, không thay đổi đặc tả hiện hành trong [USER_FLOWS](../../product/USER_FLOWS.md):

1. **Sidebar phải có nút đóng/ghim kèm phím tắt `M`:** giúp người đọc giấu nhanh panel công cụ để tối đa hoá diện tích trang truyện nhưng vẫn mở lại được bằng một phím hoặc nút nổi (`Open sidebar`).
2. **Nút xoay vòng nhanh kèm bánh răng mở thẳng đúng tab cài đặt:** mô hình nút xoay vòng trong sidebar (`Fit Both`, `Normal Progress`) kết hợp biểu tượng bánh răng mở thẳng tab tương ứng (`Image fit`, `Page Layout`) giảm số bước thao tác khi cần tinh chỉnh mà không làm rối giao diện đọc chính.
3. **Ẩn tuỳ chọn phụ thuộc chế độ (`Offset Double Spreads`):** chỉ hiển thị nút bù trang đôi khi người dùng chọn `Double Page` giúp sidebar gọn hơn và tránh gây hiểu nhầm ở chế độ đọc đơn hoặc cuộn dọc.
4. **Hành vi an toàn ở cuối chương (`Automatically advance chapter on last page: Disabled`):** mặc định dừng ở trang cuối thay vì tự nhảy chương giúp người đọc (và luồng dịch/đọc của MangaT) không bị chuyển chương ngoài ý muốn khi bấm lướt nhanh.
5. **Trang `Keybinds` dễ khám phá và tuỳ chỉnh:** liệt kê rõ toàn bộ phím tắt ngay trong `Reader Settings` kèm khôi phục mặc định giúp người dùng tự tra cứu và chỉnh theo thói quen đọc trái-sang-phải hoặc phải-sang-trái.

## Các mục còn thiếu bằng chứng (nếu cần bổ sung)

1. Chụp hoặc ghi lại trạng thái hiển thị khi bật `Header Shown` và khi sử dụng `Long Strip` / `Wide Strip` (để xác nhận cách giữ vị trí đọc khi chuyển giữa đọc trang đơn và cuộn dọc).
2. Kiểm tra hành vi trang đôi khi bật/tắt `Offset Double Spreads` (xử lý trang bìa và cặp trang chẵn/lẻ).
3. Kiểm tra đảo chiều phím `ArrowLeft` / `ArrowRight` khi chuyển sang `Right To Left`.
4. Thử các phím tắt chưa kiểm chứng trong bảng (`W`/`S`, `.`/`,`, `F`, `O`) và thao tác kéo/bấm trực tiếp trên thanh tiến độ.
