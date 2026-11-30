# DATA-RESEARCH-003 — Manga Nhật thực tế, pilot đang một phần

Ngày: 2026-11-17. **Trạng thái: partial, chưa hoàn thành Manga pilot ba tác phẩm.** Đợt này chuyển ưu tiên sang Manga nguyên tác Nhật. [Pepper&Carrot](RESEARCH-002.md) được giữ nguyên làm **supplementary Western webcomic**; tạm dừng mở rộng/hoàn thiện nó như bước chính. Số edition/pair/rendering của comic đó không tính vào mục tiêu Manga Nhật.

## Kết quả thật và phần thiếu

| Chỉ tiêu | Đã có | Chưa đạt |
| --- | --- | --- |
| Shortlist nguồn thực tế | 25 tác phẩm: 24 từ metadata publisher Jump+, 1 từ nguồn tác giả | 24 tác phẩm mới là metadata; original/visible language ở cấp ảnh chưa xác minh |
| Tác phẩm nguyên tác Nhật tải thật | 1: ブラックジャックによろしく, 佐藤秀峰 | Còn thiếu hai tác phẩm khác cho pilot ba nhóm tình huống |
| Chapter liên tiếp | 7 chương trong tập 1 | Chưa có 3–5 chapter liên tiếp ở mỗi tác phẩm của bộ ba |
| PDF/page | 209 trang PDF, render/decode toàn bộ | Không gọi mọi trang PDF là trang truyện |
| Trang nội dung độc lập | **194 trang có SHA-256 khác nhau** | Chỉ từ một tác phẩm y khoa; chưa đủ đa dạng hành động/kiếm thuật và đời thường/tình cảm |
| Ngoài nội dung | 3 trang bìa/mục lục và 12 trang ngăn lặp | Không cộng các trang ngăn lặp vào số trang nội dung |
| Edition đã tải | 1 edition tiếng Nhật | Bản Anh có link chính chủ nhưng chưa tải; chưa có Việt/Trung/Hàn đối chiếu |
| Review layout | Sơ bộ toàn tập qua contact sheet; **40/40 trang chọn đã xem kỹ ở ảnh trang riêng** | Đạt mốc 30–50 trang về xem layout; chưa là annotation toàn chữ/ô thoại hoặc benchmark OCR |
| Nháp có bằng chứng | 22 vùng chữ; 55 mục memory gồm 36 thuật ngữ/thực thể/nhân vật/chức danh, 11 sự kiện và 8 xưng hô | Agent-proposed; chưa human-approved/ground truth |
| Dịch nháp và đối chiếu độc lập | 12 nhóm nháp Nhật → Việt trực tiếp từ vùng ảnh Nhật | 0 cặp với edition dịch độc lập; chưa có pair Manga được thẩm định nghĩa |

[Catalog metadata](research-003-catalog.jsonl) phân biệt metadata-only với downloaded/decoded/visually reviewed. Các nhóm thể loại của shortlist là triage từ tên và quảng bá publisher, không phải nhãn layout đã xem. Không tuyển bằng rating. Ba ứng viên có chủ đích ban đầu: 怪獣８号 cho hành động/thuật ngữ, 正反対な君と僕 cho đời thường/xưng hô, ブラックジャックによろしく cho thoại chuyên ngành/nhiều nhân vật. Hai ứng viên Jump+ chưa được tải ảnh vì chưa xác lập phạm vi dùng dataset phù hợp với điều kiện nguồn.

## MangaDex: gọi trực tiếp thành công sau khi đổi quyền môi trường

Ở lần dò đầu, đã gọi **HTTP API trực tiếp trước khi thử browser**: `/ping`, `/manga?limit=20&originalLanguage[]=ja&contentRating[]=safe` và `/docs/`, bằng User-Agent nhận diện MangaT. Các request ngoài sandbox khi ấy vẫn bị `Connection reset by peer` trước HTTP response. DNS phân giải được; TLS bình thường có xác thực certificate cũng reset. Không có HTTP status 401/403/429 để kết luận thiếu login, rate-limit hoặc nguyên nhân cụ thể. Không có proxy được cấu hình trong các biến môi trường đã kiểm tra; chỉ ghi có/không, không xuất credential hoặc nội dung config riêng.

**Bằng chứng từ người dùng cùng ngày:** output terminal được gửi trong chat cho thấy `GET /ping` với User-Agent nhận diện MangaT, không có Authorization, bắt tay TLS 1.3 và xác thực chứng chỉ thành công, nhận HTTP/2 200 cùng body `pong`. Đây là bằng chứng terminal người dùng, tách khỏi lần agent tái hiện bên dưới. Chỉ lưu bản tóm tắt kỹ thuật đã lược bỏ địa chỉ mạng/header riêng, không lưu cookie/session.

Thử browser là bước bổ sung để phân biệt đường mạng, không phải cách bắt buộc dùng API. Chrome bị **site-safety gate của công cụ** từ chối trước khi cho quan sát trang; không có user permission prompt hoặc auto-review rejection. Không chuyển browser/surface hoặc tìm đường vòng sau chặn. Không có bằng chứng tài khoản bị quét/khóa. Người dùng sau đó cho biết đã có GPT Browser đăng nhập; việc mở Chrome mới thay vì nhận diện tab sẵn có là bước thao tác thừa, được ghi nhận.

Tải được [policy chính chủ trên GitLab](https://gitlab.com/mangadex-pub/mangadex-api-docs/-/blob/main/index.md). URL connection-requirements thử ban đầu trả 404. Sau khi người dùng cung cấp trang docs Search, đã tìm và đọc được [source Search](https://gitlab.com/mangadex-pub/mangadex-api-docs/-/blob/main/03-manga/search.md) và đúng [Limitations/Requirements](https://gitlab.com/mangadex-pub/mangadex-api-docs/-/blob/main/2-limitations.md) từ repo chính chủ: Search dùng GET /manga; requirements ghi TLS 1.3 với SNI, User-Agent không giả mạo, không Via và chính sách CORS/rate limit. Đọc tài liệu lúc ấy không được tính là test API thành công. Nguồn ảnh/CDN và metadata API vẫn là hai khả năng riêng cần kiểm thử.

**Thử lại theo yêu cầu người dùng sau khi quyền chạy lệnh đổi sang full access, network enabled:** agent dùng `curl` thông thường, TLS 1.3 có xác thực chứng chỉ, User-Agent nhận diện MangaT, không token/cookie và không đổi route mạng. `/ping` trả HTTP/2 200, body `pong`; `GET /manga?limit=3&originalLanguage[]=ja&contentRating[]=safe` trả HTTP/2 200, JSON `result: ok` với ba bản ghi metadata. Đây là test trực tiếp của agent, không phải browser session. Chưa xác định được nguyên nhân duy nhất của reset trước đó; việc thành công sau đổi quyền không đủ chứng minh quan hệ nhân quả.

Response gốc, hash và bản ghi chuẩn hóa của ba tác phẩm được giữ ngoài Git; original language/available translated languages mới là khai báo metadata, chưa xác nhận trên ảnh hoặc kiểm tra độ đầy đủ chapter. Đây là probe kết nối, **không tự thêm ba tác phẩm ngẫu nhiên vào shortlist tuyển chọn**. Schema riêng cho metadata cấp tác phẩm không giả tạo edition chưa thu được. Kết quả hiện tại: **3 metadata MangaDex, 0 chapter và 0 ảnh tải**. Quyền điều khiển browser chưa được thử lại và không được suy ra từ quyền mạng của lệnh. Kết luận trước đó gộp lỗi API và chặn browser thành giới hạn mọi đường truy cập là quá rộng; hai cơ chế cần được theo dõi riêng.

## Nguồn đã thu được: bản Nhật từ tác giả

[Điện thư Bato / Sato Manga Works](https://www.densho810.com/free/) công bố ZIP chứa PDF không khóa cho tác phẩm *ブラックジャックによろしく* / *Give My Regards to Black Jack*, tác giả **佐藤秀峰 / SHUHO SATO**. Dữ liệu tải từ chính trang được cấp phép này, không lấy scan sách in hoặc gán giấy phép sang tác phẩm khác. Giữ raw ZIP/PDF, URL, timestamp, ETag/Last-Modified và trang điều kiện.

Điều kiện tác giả cho phép dùng lại/biến đổi trong phạm vi quy định, yêu cầu credit tên tác phẩm/tác giả, có hạn chế Kindle/ebook store và yêu cầu báo cáo sau khi công khai secondary use. Đây không phải public domain hoặc CC license. Đợt này chỉ nghiên cứu local, chưa xuất bản pack, chưa gửi email hay liên hệ người khác. Khi muốn công bố phải kiểm tra đủ nghĩa vụ và quyền thành phần liên quan. Điều kiện không mở rộng sang *新ブラックジャックによろしく*.

HEAD cho thấy ZIP Nhật **343.497.422 byte**, ZIP Anh **403.640.188 byte**. Cap thử ban đầu 250 MiB/file chặn cả hai trước khi tải body; manifest giữ lỗi cap đó. Sau khi đo, chỉ nâng cap riêng Nhật lên 400 MiB. Tải Nhật hoàn tất, CRC ZIP đạt, giải nén đúng member PDF **354.097.132 byte**, giữ nguyên nguồn. Hoãn Anh vì lưu cả ZIP/PDF/ảnh hai edition sẽ vượt ngân sách 1 GiB. Không tải cả 13 tập.

Pypdf xác nhận 209 trang, không mã hóa, **0 trang có text layer trích được**. Đã render bằng Poppler `pdftoppm`, cạnh dài 1600 px, JPEG quality 88; đây là biến thể dẫn xuất, PDF nguồn vẫn giữ nguyên. Decode tất cả ảnh; không gọi việc render/decode là chạy OCR. SHA-256 ZIP: `ec7bbb4ce4f719536a2d58f29eb2c665d19b0769303efe009b4d98cccad699e1`; PDF: `a2ad133db82a21cefce1acccb5548de10d2d74118c1519d86ede8566b02ca8b4`.

## Chapter, ngữ cảnh và layout

Các ID trang `bj01ja:pdf-page:NNN` dùng **PDF 1-based**, không giả định bằng số trang in. Mapping dưới đây do assistant xem tiêu đề/mục lục/trang ngăn và ảnh thumbnail, chưa được người duyệt.

| Chapter | Trang PDF nội dung | Trang có tiêu đề | Số trang |
| --- | --- | ---: | ---: |
| 1 | 3–58 | 4 | 56 |
| 2 | 61–84 | 62 | 24 |
| 3 | 87–108 | 88 | 22 |
| 4 | 111–142 | 112 | 32 |
| 5 | 145–164 | 146 | 20 |
| 6 | 167–186 | 168 | 20 |
| 7 | 189–208 | 190 | 20 |

Tổng 194 trang; 12 trang ngăn (59–60, 85–86, 109–110, 143–144, 165–166, 187–188) có cùng hash và giữ nguyên vị trí trong edition. Không dedupe làm mất thứ tự truyện. Bìa/mục lục là PDF 1–2 và 209.

| Đặc điểm đã thấy trên ảnh riêng | Page ID rút gọn | Bằng chứng / giới hạn |
| --- | --- | --- |
| Chữ Nhật dọc | 008, 017, 020, 023, 034, 035, 065, 146 | Đã xem trực tiếp; khác với chỉ khai báo language từ metadata |
| Furigana | 008, 065, 146 | Kana nhỏ cạnh kanji/tên nhân vật |
| Đọc phải-sang-trái | 008, 017, 023 | Gợi ý thứ tự theo bố cục và mạch thoại; chưa annotation toàn tập |
| Thoại hét, ô bất quy tắc/lớn | 017, 020, 146 | Phần chữ và đường viền khác nhau; chưa có mask chuẩn |
| SFX/chữ đè lên tranh | 017, 020, 146 | Không mặc định xóa/inpaint được |
| Nhiều vùng thoại/nhân vật | 023, 146 | Speaker attribution chưa đầy đủ |
| Nền phức tạp, chữ viền tương phản | 034, 035 | Chữ dọc trên cảnh thành phố |
| Bảng/chữ phụ nhỏ và tên | 023, 065 | Cần giữ liên kết chú thích/reading thay vì flatten |
| Ô nối/chồng; nhiều semantic block cùng ô | Chưa xác nhận | Không gắn nhãn đoán từ thumbnail |
| Tên chiêu/kiếm thuật, chuyển đổi xưng hô tình cảm | Chưa bao phủ | Thuật ngữ y khoa không thay cho nhóm này |

Đã xem kỹ đủ 40 page ID thật trong `reports/deep-review-queue.jsonl`: 8 trang ở đợt trước và 32 trang bổ sung có bản ghi riêng trong `normalized/page-review-followup.jsonl`. Mỗi bản ghi bổ sung giữ page/chapter ID, hash ảnh, độ phân giải hiển thị, đặc điểm quan sát được, ghi chú ngữ cảnh và kỳ vọng thử nghiệm nháp. Xem kỹ layout không có nghĩa đã chép hết chữ, xác minh toàn bộ speaker hoặc thẩm định nghĩa cả trang.

22 nháp vùng chữ gồm sáu vùng cũ trên trang 008 và 16 vùng bổ sung trên 11 trang, gắn với 12 nhóm dịch. Bbox gần đúng, theo đúng hash và kích thước ảnh dẫn xuất, không phải mask ô thoại. Thứ tự bổ sung chỉ là thứ tự trong nhóm, không giả định đã annotation thứ tự cả trang. Không chuyển box/order sang bản dịch khác. Text được assistant chép từ ảnh, dấu câu còn là nháp; không gọi là OCR hoặc human annotation.

55 mục memory có evidence page IDs, project/work scope, chapter/known-from, supplied/original language và cờ `agent_proposed`. Chúng gồm 36 thuật ngữ/thực thể/nhân vật/chức danh, 11 sự kiện và 8 cách xưng hô. Đây là thông tin của truyện/lời nhân vật, không phải lời khuyên hay xác nhận y khoa/bảo hiểm ngoài đời. Target term chưa được duyệt. Mốc tên đầy đủ nhân vật chính được sửa từ trang 065/chương 2 về trang 012/chương 1 vì đã xem thấy lời giới thiệu sớm hơn; giữ lịch sử giá trị cũ và bằng chứng sửa. Kiểm tra chronology ở bảy mốc cuối chương không trả ghi chú trước thời điểm biết: chẳng hạn caption tử vong ở trang 138 không xuất hiện khi truy hồi đến hết chương 3.

## Bộ xem xét bổ sung và bản dịch nháp

Các trang mới xác nhận thêm trang màu/chữ trắng trên nền đen (112), tiêu đề ngang có viền (062, 088), chữ lớn ngoài ô thoại (051, 124), bưu thiếp viết tay nghiêng (104), giọng máy trả lời điện thoại (040, 044, 062), chú thích chuyên môn ở lề (195), và trang chỉ có nét/chữ hiệu ứng mà không thấy thoại thường (042). Grouping nhiều khối chữ trong ô vẫn là ứng viên, chưa thành mask chuẩn. Các quan sát này bổ sung bảng đặc điểm đợt đầu ở trên, không suy diễn đã xác minh mọi trang của tập.

`normalized/translation-drafts.jsonl` chứa **12 nhóm Nhật → Việt do assistant dịch trực tiếp từ ảnh**, liên kết tới 16 vùng bổ sung và ngữ cảnh trang. Có trường hợp một câu nằm ở hai vùng; giữ liên kết thay vì ép một box thành một câu. Mọi nhóm đều có `reference_edition_id: null`, `parallel_reference: false`, `human_approved: false`; không tính vào cặp dịch tham chiếu độc lập, không back-translation, không gọi là L4 đã thẩm định. Ghi rõ chỗ cách diễn đạt đích có diễn giải thêm hoặc cách xưng hô chưa chốt.

`reports/review-followup.html` là trang xem local cho 32 trang bổ sung, ghi chú và bản dịch nháp có khung vùng gần đúng. Ảnh vẫn là asset gốc dẫn xuất hiện có; không inpaint, không dàn chữ mới, không sửa PDF/ZIP. File này và nội dung truyện chỉ nằm ở staging ngoài Git. Snapshot trước khi cập nhật được giữ trong thư mục revisions của đợt nghiên cứu.

## Nguồn chờ bổ sung và cách tiếp tục

[Manga109-s chính chủ](https://manga109.github.io/manga109-project-website/en/index.html) phù hợp mục tiêu layout chuyên nghiệp, có annotation chữ/khung/nhân vật. Truy cập cần grant; không lấy mirror không được cấp quyền. Người dùng **xác nhận đã có quyền Manga109-s**, nhưng chưa cung cấp đường dẫn local hoặc vị trí grant để công cụ sử dụng. Đây là thiếu thông tin truy cập, không kết luận người dùng chưa có quyền. Sau đó người dùng chốt **MangaDex là nguồn chính để lấy tác phẩm và nhiều edition dịch**; không chờ Manga109-s làm điều kiện tiếp tục, và không coi dữ liệu nguồn khác là đã đạt yêu cầu MangaDex.

Inventory public của [repo cấp phát](https://huggingface.co/datasets/hal-utokyo/Manga109-s-v2023/tree/main) cho thấy ZIP khoảng **3.332.417.353 byte**, vượt ngân sách tải 1 GiB. Chưa tải file gated hoặc đọc token máy. Nếu có local archive, có thể chọn ba tác phẩm và lấy mẫu trực tiếp, không cần chép cả gói lên OCBOOT. Giữ điều kiện riêng Manga109-s: có giới hạn chia sẻ/phát hành ảnh, không gán quyền nguồn này sang nguồn khác. Chưa công bố pack.

Jump+ trả được HTML chapter và page metadata của các ứng viên, nhưng [điều khoản](https://shonenjumpplus.com/article/terms_of_service) không thiết lập quyền tạo bộ dữ liệu dự án ngoài sử dụng cá nhân. Vì thế đợt này giữ shortlist metadata, **0 ảnh Jump+ tải**. Không vượt paywall, giải mã/scramble, đăng ký tài khoản hoặc thay bằng nguồn không rõ phép. Đủ quyền đọc miễn phí không được báo là đủ quyền phân phối fixture.

## Staging, kiểm tra và giới hạn sản phẩm

Dữ liệu local ở task directory `DATA-RESEARCH-003` dưới `MangaT-data` trên ổ đã chỉ định, tách `raw`, `derived`, `normalized`, `evidence`, `manifests`, `reports`, `tools`. Đường dẫn thiết bị/máy chỉ lưu local; không có ảnh/corpus/PDF/credential trong Git. [Schema nghiên cứu](research-003-record.schema.json) không phải migration DB ứng dụng.

Đã kiểm ZIP CRC, hash nguồn, PDF pages/encryption/text layer, render và decode ảnh, ID/thứ tự trang, duplicate chính xác, chapter ranges, tham chiếu memory/bbox và chronology. Chỉ nội dung Nhật của một tác phẩm được kiểm ảnh; không gọi metadata-only là downloaded hoặc gọi nhìn thumbnail là deep review. Chưa chạy OCR engine, model dịch/evaluator, alignment song ngữ hoặc đánh giá semantic đầy đủ. Không tải weights/embedding.

Mốc **30–50 trang xem kỹ layout đã đạt với 40 trang**. Mục tiêu ba tác phẩm, ba nhóm tình huống, edition dịch độc lập và fixture có annotation/OCR/dàn chữ kiểm chứng vẫn **chưa đạt**. Hướng tiếp tục do người dùng chốt là MangaDex để tuyển tác phẩm và các edition dịch. Agent đã xác nhận API trực tiếp hoạt động qua `/ping` và ba metadata; bước tiếp theo là tuyển tác phẩm có chủ đích và xác minh chapter/edition/nguồn ảnh trong phạm vi truy cập hợp lệ. Browser site-safety vẫn là giới hạn riêng, không đổi route/browser để né quyết định chặn. Manga109-s là nguồn bổ sung có grant do người dùng báo, không còn là phụ thuộc bắt buộc. Phần một tác phẩm từ tác giả không được tính thay kết quả MangaDex hoặc thay mục tiêu ba tác phẩm bằng số file lớn. Không deploy/fork/push hoặc thay kiến trúc. Các quyết định sản phẩm vẫn thuộc [decision register](../decisions/DECISIONS.md).

## Bổ sung docs Search và phiên browser người dùng

Người dùng đã gửi ảnh MangaDex hiển thị trong GPT Browser và xác nhận đăng nhập, cùng [URL Search docs](https://api.mangadex.org/docs/03-manga/search/). Ảnh là bằng chứng trang tải trên browser của người dùng tại thời điểm chụp; không phải response API từ tiến trình nghiên cứu hoặc bằng chứng tool đã đọc được session. Không yêu cầu đăng nhập lại, không trích cookie/token ra ngoài.

Công cụ web không mở được URL docs trực tiếp; đã tải đúng file Markdown Search từ repository chính chủ trên GitLab (8.442 byte) và Limitations/Requirements (10.781 byte), cùng tree metadata để tìm đúng đường dẫn. Source Search có ví dụ request tìm tên/tag không kèm Authorization; chỉ từ ví dụ đó không kết luận mọi endpoint hiện hành đều không cần xác thực. Ví dụ docs không thay thế test trực tiếp.

TLS/SNI/User-Agent/Via là các yêu cầu phải đáp ứng, chưa phải nguyên nhân reset được chứng minh. Output người dùng cung cấp sau đó xác nhận `/ping` không token hoạt động từ terminal như mục bằng chứng mới ở trên; không xác nhận các endpoint dữ liệu. Browser site-safety denial trước đó vẫn giới hạn thao tác của agent: không chuyển sang phiên GPT Browser hoặc surface khác để vòng chặn. Các tài liệu kỹ thuật được đọc ở repo GitLab riêng; không dùng repo làm proxy lấy nội dung truyện. Chưa tải thêm chapter/page từ MangaDex.
