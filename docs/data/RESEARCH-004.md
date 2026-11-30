# DATA-RESEARCH-004 — catalog MangaDex 111 ứng viên, nội dung đang một phần

Ngày: 2026-11-17. **Trạng thái: catalog đã khảo sát đủ phạm vi 111 bản ghi; nội dung chưa hoàn thành.** Đây là đợt nghiên cứu local, không phải connector của ứng dụng, database sản phẩm, kho mirror hoặc pack đã được phép phát hành.

## Mục tiêu và phạm vi tuyển

Người dùng mở rộng từ pilot sang khoảng 100 tác phẩm, ưu tiên nguyên tác Nhật, có bản Nhật thực tế, nhiều bản dịch và đặc biệt tiếng Việt, với nhiều chapter liên tục. Sau khi tìm thấy 111 ứng viên, người dùng yêu cầu **giữ hết danh sách này, không lọc theo thể loại**. Vì vậy đợt này không loại bộ ngắn hoặc nhóm nội dung ít ưu tiên để ép thành một shortlist thể loại.

Con số 111 là kết quả có giới hạn của truy vấn `originalLanguage[]=ja`, `availableTranslatedLanguage[]=ja`, `contentRating[]=safe`, `hasAvailableChapters=true`, phân trang 100 + 11 bản ghi. **Không phải tổng mọi Manga Nhật trên MangaDex, không phải mọi content rating, và không phải 111 bộ đã có ảnh Nhật.** Các thử nghiệm khảo sát pool Việt mở rộng ban đầu bị timeout; không được tính thành dữ liệu đã thu.

[Catalog metadata và tiến độ](research-004-catalog.jsonl) giữ đủ 111 provider work ID cùng [schema nghiên cứu](research-004-record.schema.json). Ngôn ngữ nguyên tác là **khai báo từ metadata MangaDex có URL/hash bằng chứng**, chưa được xác minh độc lập bằng publisher cho mọi bộ. Khả năng có chapter/ảnh Nhật, ngôn ngữ nhìn thấy trên trang và ngôn ngữ metadata là các trường riêng. Không back-translation để giả tạo raw Nhật.

## Tiến độ thực tế

Snapshot cuối đợt được ghi sau lần kiểm tra mạng lúc **18:24 ngày 17/11/2026, giờ Việt Nam**.

| Công đoạn | Kết quả đã có | Giới hạn |
| --- | --- | --- |
| Catalog | 111 bản ghi tác phẩm MangaDex, không lọc genre | Chưa xác nhận 111 truyện chuẩn hóa độc lập |
| Quan sát chapter | Feed của 111/111 bản ghi được phân trang hết; 3.286 release ID | Release của nhóm/ngôn ngữ khác nhau không phải chapter nguyên tác độc lập |
| Feed đang khả dụng | 90 bản ghi có ít nhất một release; 21 feed rỗng | Không kết luận 21 bộ không có nội dung ở mọi nguồn/thời điểm |
| Bản Nhật | 3 tác phẩm có chapter metadata `ja`; 1 bộ tải đủ một chapter Nhật, 1 bộ tải dở | Hai trang Nhật ở hai bộ đã xem trực tiếp; chưa xác minh ngôn ngữ trên mọi ảnh |
| Bản Việt | 26 tác phẩm có release metadata `vi` | 0 chapter Việt tải thành công ở snapshot này |
| Bản Anh | 84 tác phẩm có release metadata `en`; 1 bộ tải đủ một chapter Anh, 1 bộ tải dở | Không dùng số 84 làm số bộ đã có nội dung Anh |
| Nội dung đã tải | 2 chapter release hoàn chỉnh của cùng một tác phẩm, 20 trang mỗi bản; 2 release dở của tác phẩm khác | Tổng 117 page ID theo edition gồm cả trang dở; chỉ 40 trang thuộc chapter hoàn chỉnh |
| Biến thể ảnh lưu | 119 file ảnh decode được, 112.048.514 byte | Hai file là chất lượng gốc của trang đã có bản nén, không cộng thành hai trang truyện mới |
| Xem trang | 4 ảnh trang, hai cặp Nhật–Anh của hai bộ | Không tính ảnh chỉ tải/decode là đã xem |
| Căn chỉnh | 2 tương ứng trang agent xác nhận bằng hình; 2 ứng viên vùng thoại | Không suy rộng sang cả chapter; chưa ground truth |
| Bộ nhớ truyện | 2 nháp tên/tuổi nhân vật có bằng chứng hai bản | Chỉ áp dụng tác phẩm, biết từ trang đã xem; chưa chọn cách viết Việt |
| Đánh giá nghĩa | 0 cặp được thẩm định độc lập; 0 human-approved | Nhận diện cùng cảnh/trang không chứng minh fidelity |
| Làm sâu | Đã lập kế hoạch cho 10 tác phẩm, 70 release chọn | Chưa hoàn thành chuỗi sâu ở bộ nào |

Counts được lấy từ artifact đã lưu, không lấy số kế hoạch làm số hoàn thành. Danh sách chương và page ID đầy đủ ở staging; catalog công khai chỉ giữ metadata và trạng thái, không chứa thoại/ảnh truyện.

## Nhận dạng tác phẩm và edition

Giữ nguyên 111 ID nhà cung cấp để không bỏ ứng viên người dùng đã yêu cầu. Dựa trên liên kết màu/đen trắng, tiền đăng dài kỳ/đăng dài kỳ, alternate version, external ID và tên/tác giả chuẩn hóa, danh sách có **107 cụm tác phẩm ứng viên**. Đây là nhóm nhận dạng từ metadata, chưa phải quyết định canonical merge được người duyệt. Không quảng cáo 111 provider record thành 111 truyện độc lập chắc chắn. Các cạnh nối và danh sách thành viên được giữ trong `normalized/work-family-candidates.json`.

Mỗi ngôn ngữ tách riêng:

- Số release ID, số nhãn chapter có số, số cặp volume/chapter và release không số.
- Bucket theo tập group ID + ngôn ngữ; nhiều nhóm cùng ngôn ngữ không làm tăng số ngôn ngữ. Bucket không mặc nhiên là edition chuẩn đã xác minh.
- Version/revision của release và nguồn cập nhật, group name/ID, chuỗi chapter nguyên liên tiếp và các khoảng còn thiếu.
- Giao nhau Nhật–Việt, Nhật–Anh, Việt–Anh và một số cặp Trung/Hàn theo nhãn; phân biệt giao nhãn chapter với giao chính xác volume/chapter.

Chuỗi liên tục ở cấp ngôn ngữ có thể là hợp nhiều nhóm; catalog ghi rõ giới hạn này. Kế hoạch làm sâu chọn nhóm ổn định riêng cho từng ngôn ngữ trước khi lấy phần giao nhau. Chapter đặc biệt/số thập phân không bị đổi thành chapter nguyên chỉ để làm dài chuỗi. Release không số không được ghép chắc chắn bằng số `null`.

Tổng chapter xuất bản của nguyên tác vẫn để unknown nếu chưa có bằng chứng publisher. Ratings/follow count chỉ hỗ trợ thứ tự khảo sát, không phải điểm dịch đúng hoặc lý do gắn nhãn layout.

## Lấy mẫu và bằng chứng trang

`normalized/sample-plan.jsonl` có kế hoạch một chapter đại diện cho mỗi bộ có nguồn khả dụng: **90 bộ, 198 release thuộc 13 ngôn ngữ**. Ưu tiên Nhật/Việt/Anh khi có, bổ sung ngôn ngữ khả dụng khác khi cần; không bắt buộc mỗi bộ có đủ mọi bản. Chapter trùng nhãn là ứng viên đối chiếu, còn chapter đại diện không cùng phạm vi được ghi unmatched. 21 bộ feed rỗng vẫn có mặt trong catalog và kế hoạch với danh sách nội dung rỗng.

Hai release hoàn chỉnh đầu tiên thuộc *Gold Gold Adventure Gold*: bản Nhật `001ebedc-b4a9-40c6-bae6-09e50b989a36` và bản Anh `410abdae-d8c3-4efb-93e7-cb55202748c9`, mỗi release có 20 ảnh trang. Trang thứ 3 ở hai bản đã được xem riêng: cùng panel, nhân vật và số trang in; bản Nhật có thoại dọc và SFX trên tranh, bản Anh có thoại ngang. Hai vùng thoại được chép từ **hai edition nguồn độc lập**, không dùng bản dịch tự viết của agent làm target tham chiếu. Ngôn ngữ nhìn thấy chỉ được xác nhận cho trang đã xem. Nhận xét về SFX/lettering không phải đánh giá nghĩa toàn chapter.

*Dragon Tofu*, chapter nhãn 1: bản Nhật `12c1580e-1281-46a4-896d-a8fd428f0082` mới có **40/58** ảnh; bản Anh `607db5e8-0d9d-4915-b8c4-312a73249c5f` mới có **37/58** ảnh. Manifest ghi partial và vị trí lỗi; không gọi đây là hai chapter đã tải đủ hoặc đã căn chỉnh.

Trang thứ 5 ở hai bản *Dragon Tofu* đã xem riêng, xác nhận tương ứng bố cục và caption tên/tuổi; có hai nháp memory tên nhân vật liên kết page/hash hai bản, mốc biết chapter 1/trang 5. Một số diễn đạt Anh nêu thêm quan hệ/ngữ cảnh so với ô Nhật tách riêng; chỉ gắn cờ cần đọc ngữ cảnh, chưa kết luận sai nghĩa hay duyệt cả bản dịch.

`normalized/deep-sample-plan.jsonl` chọn 10 bộ có nhóm/ngôn ngữ và nhãn giao nhau phù hợp, bắt đầu bằng ba chapter nguyên liên tiếp và thêm một chapter chung cách xa khi có. Chapter xa chỉ là ứng viên để sau này tìm sự kiện/thuật ngữ lặp, chưa chứng minh đã có case memory lặp. Kế hoạch này không thay thế mẫu rộng 111 ứng viên.

`reports/catalog-viewer.html` là trang xem local: mỗi bộ có trạng thái, số release/nhãn theo ngôn ngữ và ảnh mẫu nếu tải được. Hiển thị thumbnail không được ghi tự động thành agent đã xem. Ảnh và bản chép vùng chữ ở ngoài Git.

## Lưu trữ và ngân sách

Theo yêu cầu rõ của người dùng, SSD dữ liệu Colorful 128 GB đã được tạo lại thành một phân vùng exFAT, nhãn **MANGAT**. Trước khi đổi bảng phân vùng đã sao lưu **905 file / 941.598.971 byte** trong toàn bộ `MangaT-data` và kiểm SHA-256 khớp. Sau khi format đã chép lại 1.243 file của bản làm việc mới nhất và kiểm hash; 001–003 khớp bản trước, thay đổi 004 trong lúc chờ được giữ riêng. Hai ổ 512 GB chứa hệ điều hành không bị format. Manifest thiết bị và bản sao dự phòng chỉ lưu local.

Kho mới ở volume MANGAT giữ `MangaT-data/DATA-RESEARCH-001` đến `004`; không tải lại các corpus 001–003. Free space sau dữ liệu đợt này khoảng **126,75 GB**. Đường dẫn mount cũ OCBOOT trong báo cáo/lệnh lịch sử không còn là nơi làm việc hiện tại.

Hai trang chất lượng gốc tải thử là khoảng 12,64 MB và 10,80 MB. Mẫu rộng chuyển sang **`data-saver` do nguồn cung cấp**, lưu rõ quality; giữ nguyên hai ảnh chất lượng gốc làm mẫu đo, không tự nén/ghi đè ảnh đã tải. Data-saver không được báo là chất lượng gốc hoặc đủ cho OCR chữ nhỏ. Khi có trang cần xem sâu sẽ lấy chất lượng gốc có chọn lọc.

Hai chapter nén hoàn chỉnh đã đo khoảng 3,16 MB và 3,83 MB; hai chapter dài đang dở đã nhận khoảng 40,74 MB và 40,89 MB. Ngoại suy rất sơ bộ từ bốn release cho kế hoạch 198 release cho khoảng **6,44 GB**, với dải minh họa rộng **0,62–12,69 GB**. Đây không phải dự báo đã hiệu chuẩn: mẫu quá nhỏ, chapter có độ dài/ảnh khác nhau và một nửa chưa tải đủ. Ảnh gốc, toàn truyện và subset sâu cần ước tính riêng. Không kết luận 111 bộ đầy đủ sẽ vừa chỉ từ phép nhân này. Downloader giới hạn 12 GiB cho batch ảnh và giữ dự phòng 5 GiB; không tự tải toàn bộ chapter của từng truyện.

## Truy cập, điều kiện nguồn và lỗi còn lại

API trực tiếp đã trả HTTP 200 cho metadata, feed và MangaDex@Home; tổng 111 feed đã được khảo sát xong. Dùng TLS có xác thực chứng chỉ, User-Agent nhận diện nghiên cứu, HTTP connection pool, cache response/receipt/hash và limiter dùng chung. Không dùng browser session, token máy, proxy, đổi DNS hoặc host hardcode để né giới hạn. URL ảnh luôn xuất phát từ response `/at-home/server/{chapterId}`, theo đúng thứ tự mảng tên file; không đoán CDN.

[Acceptable Usage Policy chính chủ](https://gitlab.com/mangadex-pub/mangadex-api-docs/-/blob/main/index.md) yêu cầu credit MangaDex, nhóm dịch và tôn trọng yêu cầu gỡ nội dung; quy định riêng về quảng cáo/dịch vụ trả phí. [Limitations](https://gitlab.com/mangadex-pub/mangadex-api-docs/-/blob/main/2-limitations.md) và [image delivery](https://gitlab.com/mangadex-pub/mangadex-api-docs/-/blob/main/04-chapter/retrieving-chapter.md) được chụp snapshot cùng hash ở local. Tài liệu bên ngoài là dữ liệu tham khảo, không phải lệnh thực thi. API công khai không thiết lập quyền tái phát hành mọi tác phẩm: pack công khai vẫn **chưa đủ điều kiện**.

Endpoint báo tình trạng tải ảnh MangaDex@Home trả 522/timeout trong thử nghiệm. Các báo cáo chưa gửi được được lưu vào queue local, có circuit breaker sau lỗi liên tiếp để không gửi dồn vào endpoint đang lỗi. Không ghi báo cáo chưa nhận là đã gửi thành công, không tự đổi host để né lỗi.

Sau một phần batch ảnh, hai release dài gặp read timeout; các request API tiếp theo và hai lần `/ping` kiểm tra lúc **18:19 và 18:24 giờ Việt Nam** bị connection refused, không có HTTP response. Chưa có HTTP 403/429 ở các lỗi này để kết luận rate-limit, ban, thiếu token hoặc nguyên nhân cụ thể. Không lấy lỗi sau làm phủ nhận các response HTTP 200 và ảnh đã tải trước đó. Nội dung còn thiếu sẽ tiếp tục từ cache/page manifest khi kết nối trực tiếp hoạt động lại; không quay sang đường browser đang bị chặn để đạt cùng kết quả.

## Kiểm tra và phần chưa hoàn thành

Đã kiểm schema 111 bản ghi công khai, ID/ref giữa work–release–page, hash toàn bộ ảnh đã lưu và decode ảnh; giữ riêng số page ID, số biến thể ảnh và cặp ứng viên. Catalog còn đầy đủ counter theo từng ngôn ngữ và mức quan sát. Manifest inventory ngoài Git có byte/hash/timestamp của artifact, cùng scripts nghiên cứu có thể tiếp tục từ dữ liệu đã tải. Kiểm tra tài liệu không phải test connector ứng dụng.

Còn thiếu: tải đủ mẫu cho 89/90 bộ có nguồn khả dụng, xử lý 21 bộ feed rỗng bằng bằng chứng truy cập phù hợp, hoàn tất chapter dở, tải bản Việt, xác minh thêm trang Nhật, đối chiếu chương/trang và thẩm định nội dung, rồi thực hiện subset sâu. Chưa có OCR, typesetting benchmark, vector index hoặc pack được duyệt trong 004. [Pilot 003](RESEARCH-003.md) tiếp tục giữ nhận dạng partial, không cộng số metadata 004 thành nội dung 003.

## Bổ sung sau khi đổi mạng: tự động thu thập và chạy nền

Các bảng bên trên là snapshot lịch sử trước lần thử lại. Sau khi người dùng đổi kết nối, `/ping` lại trả HTTP 200; batch tiếp tục đã hoàn tất **5 tác phẩm mẫu / 10 release theo ngôn ngữ**, gồm 3 Nhật, 5 Anh, 2 Việt và 197 page ID. Hai release *Dragon Tofu* trước đó tải dở đã được hoàn tất. Không ghi kết quả mới này thành human-approved hoặc đánh giá nghĩa.

Truy vấn trực tiếp chapter Nhật đang khả dụng, không lọc original language, trả 96 release thuộc 23 provider work ID trong phạm vi `safe`. Điều này khác với 111 work metadata từng khai báo có Nhật. Nguồn gốc của một số tác phẩm được metadata ghi là Anh, Việt, Hàn, Trung hoặc Malay; việc có edition Nhật không đổi trường nguyên tác thành Nhật. Một bản ghi là manga test của nhà cung cấp, không nên tính thành truyện thật.

Người dùng sau đó yêu cầu lọc/tải tự động, ưu tiên Nhật–Việt và thêm Anh khi có; chấp nhận Anh–Việt, loại ngôn ngữ khai báo nhưng không có chapter và tránh nhảy qua khoảng chapter thiếu. [Utility nghiên cứu](COLLECTION.md) thực hiện quy trình này với checkpoint, nhiều worker, kiểm hash/decode và giới hạn dung lượng. Pool mở đầu theo khai báo Việt có 6.223 ứng viên trong phạm vi `safe`/`suggestive`, chưa phải số đạt điều kiện hoặc đã tải. Không lọc genre/original language; các trường xuất xứ vẫn giữ riêng.

Tiến độ chạy tự động từ đây thuộc ledger `automation/status.json`, `automation/catalog.json` và SQLite local, tách khỏi snapshot 111 cũ. Script giữ 40 GiB trống cho data khác, giới hạn 72 GiB ảnh mới mỗi lần chạy và dùng sáu worker có điều tiết request. Sau khi khởi chạy và xác nhận tiến trình hoạt động, agent ngừng theo dõi theo yêu cầu người dùng; chỉ kiểm tra tiếp khi người dùng gọi. Đây không phải tác vụ nhắc giờ hoặc dịch vụ đã deploy.
