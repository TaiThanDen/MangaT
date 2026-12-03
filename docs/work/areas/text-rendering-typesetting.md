# Vẽ lại chữ sau dịch: hiện trạng, kết quả thử và đề xuất cải thiện

Cập nhật: 2026-12-01. Báo cáo khảo sát và kết quả thử nghiệm. Yêu cầu và đề xuất do [decision register](../../decisions/DECISIONS.md) sở hữu. Thiết kế mức kiến trúc do [TEXT_RENDERING](../../architecture/TEXT_RENDERING.md) sở hữu. Bằng chứng đánh giá do [EVALUATION](../../quality/EVALUATION.md) sở hữu.

## Bản thử trong checkout riêng ngày 2026-12-01

Phạm vi là bộ vẽ Qt cục bộ. Mã thử nằm trong checkout cách ly, có các patch để phục hồi và một patch đã kiểm tra áp dụng trên trạng thái runtime đang làm việc. Tích hợp vào checkout app chờ O-011. Các phần bên dưới mục này ghi lại khảo sát nền ngày 2026-11-30.

- Luồng tự động nhận mã tiếng Việt của app `VIN` và viết hoa có dấu theo mặc định. Tùy chọn viết thường ghi đè mặc định với lời thoại thường. Các dấu định dạng rõ ràng ở bản dịch được chuyển thành span đậm, nghiêng hoặc hoa. Có thể sao chép định dạng của cả ô nếu toàn bộ câu nguồn đã được đánh dấu. Việc nhận dạng định dạng trực tiếp từ pixel và căn chỉnh span nguồn/đích trong câu còn cần bước riêng. Khi thu chữ tự động, cỡ chữ rich text đã đặt theo pixel được quy đổi sang tỷ lệ so với cỡ gốc của ô.
- Ô OCR một dòng dùng vùng an toàn của ô thoại khi có mặt nạ. `smart_scaling` giới hạn chữ theo khung OCR trong trường hợp một dòng không có mặt nạ. Ngắt tại khoảng trắng hoặc dấu gạch nối, giữ âm tiết quá rộng nguyên vẹn để đo lại và thu chữ khi cần. Khi bật căn giữa và ô có một vùng thoại, dùng tâm ô thay cho tâm OCR.
- Reader dùng sàn thử nghiệm là 12 px hoặc chiều ngắn của trang chia 80 và làm tròn lên, lấy giá trị lớn hơn. Nếu thấp hơn sàn, bộ vẽ lưu cả câu kèm vị trí vào PNG bản dịch. Chỉ khôi phục dòng chữ nguồn nếu dòng đó nằm ngoài vùng vẽ của các bản dịch khác. Reader hiện nội dung bên dưới ảnh và báo tên font đã thay thế nếu font yêu cầu thiếu. Khi có hai trang, nội dung gắn với từng trang. Các tham số bóng đổ của vùng đã nối vào lớp vẽ.

| Ca đo cục bộ | Trước | Sau |
| --- | --- | --- |
| OCR một dòng, câu dài, `balloon_fill` và căn giữa | 9 px, 1 dòng | 29 px, 6 dòng, mực ngoài mặt nạ 0% |
| OCR lệch ngang, cùng cấu hình | −80 px | 0 px |
| Từ ngắn trong ô hẹp, cùng cấu hình | 57 px, 3 đoạn giữa âm tiết | 28 px, 1 dòng liền |
| Ô nhỏ, `smart_scaling`, câu dài | 61,5% mực ngoài mặt nạ | 0% ở mức 9 px khi đo bộ vẽ. Reader chuyển câu xuống vùng chữ riêng ở mức này |
| Toàn bộ ma trận tổng hợp, dùng cùng mặt nạ | 18/90 ca có trên 1% mực ngoài mặt nạ | 0/90 ca vượt mức đo 1% |

Đã xem ảnh trước/sau và phát lại ba trang đã lưu từ chương 3 với bản dịch, OCR và ảnh đã xóa chữ có sẵn. Lượt phát lại không có mặt nạ ô thoại của lần chạy cũ. Trong 30 vùng, 11 vùng dùng chữ ngoài ô. Một cụm thoại rất hẹp trước đây tách giữa âm tiết, sau sửa hiện từng âm tiết trọn vẹn. Thử nghiệm này đo hành vi dàn chữ, chưa phải bằng chứng chất lượng dịch hay nghiệm thu cả chương.

Ở trang 2, OCR đã lưu chia một câu thành hai vùng trong cùng ô. Bản thử cũ khôi phục dòng nguồn của vùng nhỏ bên dưới chữ dịch của vùng còn lại. Sau khi thêm kiểm tra giao nhau, lượt phát lại giữ nguyên bản dịch ngoài ô và bỏ lớp chữ nguồn tại đúng vùng bị chồng. Ca kiểm thử hồi quy tái hiện lỗi trước khi sửa và qua sau khi sửa. Việc gom lại đúng câu từ đầu thuộc bước nhóm vùng OCR.

## Phạm vi và phương pháp của khảo sát nền

- Đã đọc mã trong `runtime/manga_translator/rendering/` và các chỗ gọi nó. Đã đọc `runtime/config/rich_text_rules.yaml`, `runtime/config/text_replacements.yaml`, `runtime/manga_translator/rendering/RICH_TEXT_RENDERING.md` và `docs/architecture/TEXT_RENDERING.md`.
- Đã chạy hàm `rendering.dispatch()` thật của app trên **ô thoại tổng hợp** vẽ bằng Pillow (ô tròn, ô chữ nhật, ô hẹp dọc, ô nhỏ), với bản dịch tiếng Việt tự viết. Không có ảnh trang thật nào được dùng. Không gọi dịch, không dùng API key, không ghi DB, không sửa mã gốc, không commit.
- Mã thử nằm ngoài repo, trong `/tmp/mangat_render_check/`: `harness.py` (ma trận 20 ca), `harness2.py` (chế độ bố cục, hiệu ứng, rich text, font). Thư mục `/tmp` không được Git theo dõi và có thể bị dọn. Muốn giữ bằng chứng thì sao chép sang nơi lưu bên ngoài Git.
- Cách đo: so ảnh trước và sau, điểm khác biệt lớn hơn ngưỡng 60 (tổng ba kênh) được tính là mực. `out%` là phần mực nằm ngoài ô thoại (đã co mặt nạ ô bằng nhân 5x5). `dx,dy` là độ lệch tâm hộp mực so với tâm ô.

**Giới hạn của số đo, cần đọc trước khi dùng:**

- Viền chữ trắng (halo) cũng được tính là mực. Với ô nhỏ, một phần `out%` là halo chứ không phải thân chữ. Ảnh xác nhận thân chữ cũng tràn ở ô nhỏ và ô hẹp.
- Vùng OCR giả lập là hình chữ nhật chia đều thành N dòng, không phải đầu ra OCR thật.
- Mọi con số là của một lần chạy trên máy này, một lần mỗi ca. Chưa lặp lại nên chưa biết độ biến thiên.

## Hiện trạng

| Mảng | Quan sát từ mã | Mức xác minh |
| --- | --- | --- |
| Chia dòng tiếng Việt | Đi qua nhánh "eng" trong `auto_linebreak.py` (`_calc_horizontal_layout`, dòng ~885, gọi `_layout_horizontal_eng`). Nhánh này tách từ theo âm tiết bằng `select_hyphenator(language)` | Đọc mã và chạy |
| Bộ tách âm tiết | `select_hyphenator('VIE')`, `'vi_VN'` và `'en_US'` đều trả `None` trong môi trường thử. Khi không có bộ tách, mã dùng `[word] if len(word) <= 3 else list(word)` (`auto_linebreak.py` dòng ~571–590), tức tách **theo từng ký tự** | Chạy thật |
| Ép không ngắt dòng | `should_force_no_wrap_single_region()` (`auto_linebreak.py:285`) trả `True` khi vùng chỉ có 1 `line` và hướng nguồn khớp hướng vẽ | Đọc mã và chạy |
| Chọn cỡ chữ | Ba chế độ đã thử: `smart_scaling`, `strict`, `balloon_fill` (kèm `balloon_fill_mask_layout`, `center_text_in_bubble`) | Chạy thật |
| Viền chữ | `disable_font_border` làm đổi pixel đầu ra | Chạy thật |
| Đổ bóng | `TextBlock` có `shadow_radius/strength/color/offset` (`textblock.py:120–123, 227–230`). Không có mã nào ngoài `textblock.py` đọc các trường này | Grep và chạy |
| Chuyển in hoa | `render.uppercase` chỉ có hiệu lực khi `target_lang == 'ENG'` (`rendering/__init__.py:149–172`) | Đọc mã và chạy |
| Markup văn bản | Chuỗi dịch dạng chữ thường không được phân tích markup. Chỉ cấu trúc `richtext.v1` mới tạo kiểu | Chạy thật |
| Font | Chọn qua `set_font()` (`text_render/_fonts.py:454`). Không tìm thấy thì rơi về `DEFAULT_FONT_FAMILY = 'Microsoft YaHei UI'` và chỉ ghi cảnh báo log | Đọc mã và chạy |
| Quy tắc rich text | `rich_text_rules.yaml` có 2 quy tắc dọc đang bật (xoay −90° cho ký hiệu, tcy cho `!?` liên tiếp). Quy tắc `common` mẫu đang tắt. `horizontal` rỗng | Đọc cấu hình |

## Kết quả thử kèm ảnh

Thư mục gốc ảnh: `/tmp/mangat_render_check/`.

### 1. Ma trận hình ô x kiểu câu (20 ca, `smart_scaling`, font Arial Unicode MS)

Ảnh tổng hợp: `sheet_matrix_round.png`, `sheet_matrix_rect.png`, `sheet_matrix_narrow.png`, `sheet_matrix_small.png`. Ảnh từng ca: `layout/m_<hình>_<câu>.png`. Số đo thô: `matrix.json`.

| Hình ô | `out%` theo 5 câu (long / short / longword / caps / mid) | Cỡ chữ | Nhận xét |
| --- | --- | --- | --- |
| round | 0.0 / 0.0 / 0.6 / 0.0 / 0.0 | 34–58 | Ổn |
| rect | 0.0 / 0.0 / 2.5 / 3.8 / 0.5 | 39–66 | Tràn nhẹ ở câu từ dài và câu in hoa |
| narrow | 4.0 / 0.0 / **22.9** / 7.2 / 2.0 | 28–52 | Từ dài tràn rõ. Câu `short` lệch dọc −11px |
| small | **61.5** / 0.0 / **71.7** / **62.9** / **59.9** | 19–27 | Chữ tràn ra ngoài elip ở mọi câu dài (xem ảnh) |

Ca ô nhỏ: cỡ chữ 19–20 cho khối chữ rộng 160–186px trong ô rộng 140px. Thuật toán chọn cỡ chữ không bị chặn bởi hình ô. Nó bị chặn bởi hộp OCR. Hộp OCR của ô nhỏ trong thử nghiệm là 100x60.

### 2. Chế độ bố cục trên 3 ca khó

Ảnh: `sheet_modes.png` (15 ô: 3 ca x 5 chế độ), ảnh từng ca: `modes/<ca>_<chế độ>.png`.

| Ca | `smart_scaling` | `strict` | `balloon_fill` | `smart` + `center_text_in_bubble` |
| --- | --- | --- | --- | --- |
| small_long | fs 19, `out%` 61.5 | fs **9**, 0.0 | fs **10**, 0.0 | giống `smart` |
| narrow_longword | fs 28, `out%` 22.9 | fs 14, 0.0 | fs 24, 0.0 | giống `smart` |
| round_off_mid (OCR lệch trái) | fs 35, `out%` 44.3, chữ chạm mép trái ảnh | fs 25, 5.8 | fs 25, 5.8 | giống `smart` |

Kết luận có bằng chứng:

- `smart_scaling` ưu tiên cỡ chữ lớn và để chữ tràn. `strict` và `balloon_fill` không tràn nhưng ở ô nhỏ cỡ 9–10px thì khó đọc (nhận định từ ảnh `modes/small_long_strict.png`, chưa có ngưỡng đọc được đã định).
- Trong ca ô lệch tâm, mọi chế độ vẫn đặt chữ quanh vị trí OCR (`dx` khoảng −92). Không chế độ nào căn lại chữ vào tâm ô thoại.
- `center_text_in_bubble` không đổi kết quả so với `smart_scaling`. `balloon_fill_mask_layout` cũng không đổi kết quả so với `balloon_fill`. Chưa xác định nguyên nhân (có thể do cách tôi truyền `bubble_mask`, hoặc do cờ cần điều kiện khác). **Không kết luận** hai cờ này vô tác dụng.

### 3. Ca đối chứng: vùng OCR 1 dòng

Ảnh: `smoke.png`, `layout/ctl_n1.png`, `layout/ctl_n2.png`. Cùng câu `mid` trong ô chữ nhật:

- 1 line: cỡ 84, chữ nằm trên **một dòng** rộng 480px, bằng chiều rộng cả ảnh, `dy` −23.
- 2 line: cỡ 56, chữ ngắt 4 dòng bằng `[BR]`, `dx,dy` = −0.5, 0.0.

Nguyên nhân là `should_force_no_wrap_single_region()`. Hàm này chỉ ép khi hướng nguồn khớp hướng vẽ. Trong thử nghiệm tôi đặt nguồn nằm ngang. Với trang tiếng Nhật dọc dịch sang tiếng Việt ngang, hai hướng khác nhau nên ép này có thể không kích hoạt. **Chưa thử** trường hợp đó. Rủi ro thật nằm ở nguồn ngang một dòng (tiếng Anh, tiếng Hàn, tiếng Nhật ngang).

### 4. Ngắt dòng tiếng Việt

Ảnh: `layout/m_narrow_longword.png`, `modes/narrow_longword_*.png`.

Chuỗi sau khi bố cục (trích từ đầu ra):

```
Nghiêng[BR]ngả, khúc[BR]khuỷu,[BR]nguệch[BR]ngoạc,[BR]Nguyễn Thị[BR]Xuyến, Trư[BR]ơng-Nghi...
```

- `Trư|ơng` bị tách giữa âm tiết. `Nghiê|m` cũng bị tách giữa âm tiết (thấy trong ảnh `sheet_modes.png`, hàng 2). Đây là hệ quả trực tiếp của `list(word)` khi bộ tách âm tiết là `None`.
- Dấu thanh và dấu mũ không bị tách khỏi nguyên âm trong các ca thử. Chuỗi thử đã ở dạng NFC. **Chưa thử** chuỗi NFD.
- Từ ghép có gạch nối (`Trương-Nghiêm-Khuyến-Thượng`) không được ưu tiên ngắt ở gạch nối.
- Ở ca dọc (`effects/vertical_rules.png`, chuỗi `Tập kíc[BR]h!!! ban[BR] đêm~ ︙`), chữ `kích` bị tách `kíc/h`. Ngắt từng ký tự là bình thường với chữ Hán dọc, nhưng với tiếng Việt thì không phù hợp. Chưa xem ảnh này kỹ, kết luận dựa vào chuỗi đầu ra.

### 5. Hiệu ứng và markup

Ảnh: `effects/*.png`.

| Mục | Kết quả | Mức xác minh |
| --- | --- | --- |
| Markup `**đậm**`, `*nghiêng*`, `[SFX: ...]`, `<b>` trong chuỗi thường | Giữ nguyên như ký tự thường, bị ngắt dòng như chữ thường (`effects/markup_plain.png`, chuỗi đầu ra có `**Không**`) | Chạy thật |
| `richtext.v1`: đậm, nghiêng, màu đỏ, viền xanh, gạch dưới, gạch ngang | Hiển thị đúng trong `effects/rich_styles.png`. Dấu nhấn (emphasis) hiện thành chấm dưới chữ `NHẤN`. Quầng sáng (glow) rất nhạt, khó thấy | Chạy thật, xem ảnh |
| `richtext.v1` kích thước chữ lẫn (`fontSize: 70`) | Hoạt động (`effects/rich_mixed_size.png`) | Chạy thật, xem ảnh |
| Rich text một dòng: cỡ chữ và vị trí | `rich_styles` ra **cỡ 11**, hộp mực 252x16, nằm sát đầu hộp OCR (`dy` −64.5). `rich_mixed_size` nằm cao hơn tâm 39px. Ảnh xác nhận chữ không căn giữa dọc | Chạy thật, xem ảnh. **Chưa rõ nguyên nhân** |
| `richtext.v1` có trường lạ (`source`) | Rich text bị bỏ (`rich_kept=False`), rơi về chữ thường, không báo lỗi | Chạy thật. Không rõ trường nào gây ra |
| Chuyển in hoa | `uppercase=True`: câu tiếng Anh thành `BUT / THEY CAN / DO IT`. Câu tiếng Việt **không đổi** | Chạy thật |
| Viền chữ | `disable_font_border=True` làm đổi pixel | Chạy thật |
| Đổ bóng | Gán `shadow_*` trên `TextBlock` **không đổi pixel nào** | Chạy thật, khớp với grep |

### 6. Font và dấu tiếng Việt

Ảnh: `fonts/*.png`. Chuỗi thử: `ẶẮẰẲẴ ỆỀỂỄ ỔỒỐỖỘ ỰỨỪỬỮ Ợ Ỵ Đặng Việt`.

| Font yêu cầu | Font thực tế được chọn | Ghi chú |
| --- | --- | --- |
| Arial Unicode MS | Arial Unicode MS | Đủ glyph, dấu xếp chồng đủ |
| Microsoft YaHei UI | Microsoft YaHei UI | Đủ glyph |
| Anime Ace v05 / Anime Ace v3 | đúng tên yêu cầu | Đủ glyph trong ảnh đã xem |
| MS Gothic | MS Gothic | Đủ glyph trong ảnh đã xem |
| Microsoft YaHei | Microsoft YaHei | Chạy được, **chưa xem ảnh** |
| **Comic Shanns Regular** | **Microsoft YaHei UI** | Tên không khớp, app âm thầm rơi về font mặc định. Tên họ font thật của file `comic shanns 2.ttf` **chưa được xác định** |

Trong 4 ảnh Anime Ace, YaHei UI và MS Gothic đã xem, mọi dấu xếp chồng của hàng chữ hoa (`Ặ Ắ Ằ Ẳ Ẵ`, `Ộ`, `Ự`...) đều hiện đủ, không có ô vuông thiếu glyph. Một font cho `Đặng Việt` ra dạng chữ hoa nhỏ xen chữ thường (`ĐặNG VIỆt`). Tôi không ghi được ảnh nào thuộc font nào, nên **chưa ghi tên font cụ thể** cho quan sát này. Dạng này gây khó đọc ở chữ nhỏ.

Cờ "clip" (`top/bot/left/right`) trong lần chạy font có giá trị `True` cho gần hết font. Đó chỉ là bitmap được cắt sát mực nên **không chứng minh** có bị cắt chữ. Không dùng nó làm bằng chứng. Ảnh không cho thấy dấu bị cắt.

## Danh sách lỗi theo mức độ

### Cao

1. **Chữ tràn ô nhỏ và ô hẹp ở chế độ mặc định `smart_scaling`.** Ô nhỏ `out%` 60–72, ô hẹp có từ dài 22.9. Bằng chứng: bảng ma trận, `sheet_matrix_small.png`, `sheet_modes.png`.
2. **Ngắt dòng tiếng Việt giữa âm tiết** (`Trư|ơng`, `Nghiê|m`). Nguyên nhân là không có bộ tách âm tiết cho tiếng Việt nên tách theo ký tự.
3. **Hai chế độ không tràn thì chữ nhỏ quá**: `strict` ra cỡ 9 ở ô nhỏ, `balloon_fill` ra cỡ 10. Chưa có sàn cỡ chữ gắn với khả năng đọc.

### Trung bình

4. **Chữ không được căn lại vào tâm ô thoại** khi hộp OCR lệch tâm (`dx` −92 ở ca `round_off`). `center_text_in_bubble` không có tác dụng trong thử nghiệm.
5. **Rich text một dòng ra cỡ rất nhỏ (11) và dính mép trên**, không căn giữa dọc.
6. **Vùng OCR 1 dòng bị ép không ngắt dòng** khi hướng nguồn khớp hướng vẽ, dẫn tới dòng dài bằng cả chiều rộng ảnh.
7. **Tên font không khớp thì rơi về mặc định không báo cho người dùng** (`Comic Shanns Regular` thành YaHei UI).
8. **`render.uppercase` chỉ áp dụng cho tiếng Anh.** Không có ngữ cảnh nào ghi lại rằng đây là chủ ý cho tiếng Việt.

### Thấp

9. **Trường đổ bóng không có tác dụng.** Cần quyết định bỏ trường hay nối vào bộ vẽ.
10. **Markup dạng chữ thường (`**đậm**`, `[SFX: ...]`) hiện ra nguyên văn.** Nếu bản dịch của mô hình có thể sinh markup này thì ký tự `**` sẽ lọt vào ảnh. Chưa kết luận được bản dịch thật có sinh markup hay không: kết quả dò `armA.txt` bằng grep không được ghi lại, nên mức rủi ro thực tế chưa rõ.
11. **Rich text có trường lạ bị bỏ không báo lỗi.**
12. **Quầng sáng (glow) rất nhạt**, khó thấy ở cỡ chữ nhỏ.

## Đề xuất sửa

Tất cả đề xuất dưới đây là **Proposed**, chưa được thử trong bản sao.

| # | Lỗi | File và hàm cần đổi | Hướng sửa |
| --- | --- | --- | --- |
| 1 | 1, 3, 4 | `rendering/__init__.py` (nhánh `smart_scaling`), `auto_linebreak.py` | Sau khi chọn cỡ chữ, tính hộp mực thật và đo độ tràn so với mặt nạ ô thoại (có sẵn trong `balloon_fill`). Nếu tràn thì giảm cỡ dần tới một **sàn cỡ chữ**, rồi thử bố cục khác (xem mục dưới) trước khi chấp nhận tràn. Bố cục ưu tiên khớp hình ô, không chỉ hộp OCR |
| 2 | 2 | `auto_linebreak.py` bước tách âm tiết (~571–590), `_fonts.select_hyphenator` | Với tiếng Việt, mỗi từ cách nhau bằng dấu cách đã là một âm tiết, nên **không bao giờ tách bên trong từ**. Chỉ cho ngắt tại dấu cách và dấu gạch nối. Nếu một từ vẫn rộng hơn dòng thì giảm cỡ chữ trước, chỉ tách ký tự khi không còn cách nào, và không tách giữa cụm nguyên âm và dấu. Chuẩn hoá NFC trước khi đo và tách theo cụm grapheme |
| 3 | 3 | `rendering/__init__.py`, config | Thêm cấu hình cỡ chữ tối thiểu theo cỡ ảnh. Khi cỡ rơi dưới sàn thì báo "không vừa" để đi vào thang dự phòng trong [TEXT_RENDERING](../../architecture/TEXT_RENDERING.md), thay vì vẽ chữ không đọc được |
| 4 | 4 | `rendering/__init__.py` (đường tính hộp đích) | Sau khi bố cục, tịnh tiến khối chữ về tâm vùng an toàn của ô (mặt nạ ô co vào) nếu hộp OCR lệch quá ngưỡng. Kiểm tra vì sao `center_text_in_bubble` không đổi kết quả |
| 5 | 5 | `auto_linebreak.py:1388, 1437` (`measure_rich_text_metrics`) và đường rich text | Tái hiện với vùng nhiều dòng và tìm vì sao cỡ rơi xuống 11 và vì sao không căn giữa |
| 6 | 6 | `auto_linebreak.should_force_no_wrap_single_region` | Chỉ ép không ngắt khi chiều rộng dòng đơn thật sự vừa trong ô. Nếu không thì cho phép ngắt |
| 7 | 7 | `_fonts.set_font` | Khi rơi về font mặc định thì trả cờ để giao diện cảnh báo. Thêm bảng kiểm tên họ font với từng file trong `runtime/fonts/` |
| 8 | 8 | `rendering/__init__.py:149–172` | Quyết định chủ ý: hoặc ghi rõ "chỉ cho tiếng Anh" trong cấu hình, hoặc hỗ trợ tiếng Việt (`str.upper()` giữ dấu đúng) |
| 9 | 9 | `textblock.py`, bộ vẽ | Bỏ trường hoặc nối vào bộ vẽ. Cần quyết định |
| 10, 11 | 10, 11 | `rich_text_rules.py:434 apply_rich_text_rules`, `rich_text_rules.yaml`, `textblock.set_translation_rich` | Thêm quy tắc `common` hoặc `horizontal` chuyển `**x**` thành đậm và `[SFX: x]` thành SFX. Với trường lạ thì ghi cảnh báo thay vì bỏ im lặng. Chỉ làm sau khi xác nhận bản dịch thật có sinh markup |

### Font phù hợp truyện tranh hỗ trợ tiếng Việt

Thư mục `runtime/fonts/` có 6 file: `Arial-Unicode-Regular.ttf`, `anime_ace.ttf`, `anime_ace_3.ttf`, `comic shanns 2.ttf`, `msgothic.ttc`, `msyh.ttc`. Thử nghiệm cho thấy các font này đủ glyph tiếng Việt cho chuỗi thử. Chưa kiểm tra giấy phép, nên **chưa kết luận được** font nào dùng được cho sản phẩm. Quy tắc dự án cấm đưa file font vào Git theo mặc định. Việc chọn font cần kiểm giấy phép trước, ghi lại ở decision register. Cần thử thêm font mã nguồn mở có phong cách truyện tranh (ví dụ họ comic hoặc handwriting hỗ trợ Latin mở rộng) bằng đúng chuỗi thử ở trên. Chưa thử font nào ngoài 6 file trên.

## Kế hoạch kiểm thử tự động

1. **Chấm điểm tràn**: tỉ lệ mực ngoài mặt nạ ô co vào, như harness. Ngưỡng đề xuất (chưa được người dùng chốt, thuộc O-007): ca nào có `out%` lớn hơn 1% bị coi là lỗi. Trừ halo bằng cách đo thân chữ khi tắt viền.
2. **Độ phủ glyph**: với mỗi cặp font và bản dịch, kiểm tra từng ký tự có glyph trong font thật (không phải font dự phòng). Cần chọn API: có thể là `QRawFont.supportsCharacter` hoặc bảng cmap. Chưa thử.
3. **Ngắt dòng**: kiểm tra không có dòng nào kết thúc giữa một từ tiếng Việt (so sánh chuỗi sau bố cục với chuỗi gốc đã bỏ `[BR]`). Phát hiện dòng mồ côi một từ.
4. **Cỡ chữ tối thiểu**: so cỡ chữ chọn với sàn cấu hình. Báo cáo cả cỡ trung vị theo trang để phát hiện nhịp chữ lệch (xem nguyên tắc "không tối đa hoá cỡ chữ từng ô" trong TEXT_RENDERING).
5. **Căn tâm**: `dx,dy` so với tâm vùng an toàn.
6. **Bộ ca cố định**: gom 20 ca ma trận, 15 ca chế độ, 4 ca font vào một bộ chạy lặp lại được, chạy hai lần để đo độ biến thiên. Dùng ô tổng hợp, vì ảnh trang thật không được đưa vào Git theo quy tắc dự án.
7. **Ca hồi quy** cho ngắt giữa âm tiết, tràn ô nhỏ, tên font không khớp.

## Rủi ro

- Sàn cỡ chữ cao sẽ đẩy nhiều ô sang thang dự phòng. Sàn thấp sẽ cho chữ không đọc được. Cần tinh chỉnh bằng trang thật.
- Sửa bố cục tiếng Việt có thể đổi bố cục của các ngôn ngữ khác nếu dùng chung nhánh "eng". Cần tách theo ngôn ngữ đích.
- Căn lại tâm ô có thể làm chữ lấn vào đuôi bóng thoại hoặc tranh. Cần mặt nạ vùng an toàn thật.
- Hàm `dispatch()` trong runtime là mã của fork gốc. Sửa trực tiếp làm khó theo dõi bản cập nhật (O-011 chưa quyết).

## Chưa kiểm chứng

- **Không có ảnh trang thật.** Chưa chạy trên 3–6 trang của một chương. Toàn bộ kết quả là ô tổng hợp.
- **Chữ gốc còn sót sau khi xoá (inpaint)**: chưa kiểm tra, vì thử nghiệm không chạy bước xoá chữ.
- **Chữ mới lệch tâm so với ô thật**: chỉ thử trên ô tổng hợp có mặt nạ do tôi vẽ.
- **Lệch baseline** giữa các font: chưa đo.
- **Chuỗi NFD** và chuỗi có ký tự tổ hợp rời: chưa thử.
- **Nguồn dọc dịch sang ngang** (trường hợp phổ biến với manga Nhật): chưa thử với ép không ngắt dòng.
- **Hai cờ** `center_text_in_bubble` và `balloon_fill_mask_layout`: chưa rõ vì sao không đổi kết quả.
- **Nguyên nhân cỡ chữ 11 và vị trí cao** ở rich text một dòng: chưa tìm ra.
- **Font Microsoft YaHei** (không UI) và Comic Shanns: chưa xem ảnh riêng. Tên họ font thật của Comic Shanns chưa biết.
- **Giấy phép các font** trong `runtime/fonts/`: chưa kiểm tra.
- **Độ ổn định số đo**: mỗi ca chạy một lần.
- **Bản dịch mẫu** `/tmp/mangat_exp/out/armA.txt`: mới dò markup bằng grep, kết quả dò không được ghi lại trong báo cáo này. Chưa kết luận về tần suất markup trong bản dịch thật.

## Ghi chú vận hành

- File này chưa được thêm vào bảng mục lục của [README khu vực](README.md). Chủ sở hữu mục lục thêm dòng khi duyệt.
- Chạy `python3 scripts/check_docs.py` và `git diff --check` trước khi commit. Chưa chạy hai lệnh này.
