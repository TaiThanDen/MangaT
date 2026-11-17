# MangaT: nghiên cứu kiến trúc và luồng dịch

Ngày nghiên cứu: 17/11/2026. Trạng thái: đề xuất để thảo luận, chưa triển khai và chưa benchmark.

> Ghi chú lịch sử: tài liệu này được viết trước các làm rõ tiếp theo trong cùng ngày. [Router](../README.md), [yêu cầu](../product/REQUIREMENTS.md), [dàn chữ](../architecture/TEXT_RENDERING.md) và [quyết định](../decisions/DECISIONS.md) là tài liệu hiện hành. Dàn chữ tự động và cleanup hội thoại thông thường thuộc core; chỉ redraw/SFX nghệ thuật nâng cao được hoãn. MangaDex có API công khai và là connector đầu tiên được đề xuất; chưa kiểm tra live tích hợp không đồng nghĩa chưa biết API có tồn tại.

## 1. Kết luận đề xuất

Xây desktop local-first, gồm thư viện, Reader/editor và một Source Browser tối giản để mở trang nguồn. Người dùng bắt đầu bằng file hoặc link; không bắt buộc cài extension. Engine dịch độc lập với giao diện và nguồn nhập. Extension là một đầu vào/đầu ra bổ sung sau khi engine ổn định.

Stack thử nghiệm: Electron + TypeScript + React; Python worker; SQLite làm dữ liệu chính; file store cho ảnh; Qdrant local cho thí nghiệm RAG; Qwen3-Embedding-0.6B là ứng viên mặc định để benchmark, đối chứng BGE-M3. Gọi model dịch/VLM qua SDK trực tiếp. Chưa đưa LangChain, graph DB, server tài khoản, kho truyện tập trung hoặc fine-tuning vào phiên bản đầu.

Đây là lựa chọn phục vụ yêu cầu mở website trong app. Tauri vẫn đáng cân nhắc nếu bỏ Source Browser hoặc ưu tiên khác, nhưng không mặc định nhẹ hơn ở mọi workload. Chưa khóa nhà cung cấp/model dịch trước khi đo trên dữ liệu Nhật–Việt, Trung–Việt và Hàn–Việt thực tế.

## 2. Phương pháp và giới hạn nghiên cứu

- Đọc tài liệu sản phẩm, README/release notes chính chủ, tài liệu nền tảng và nghiên cứu gốc.
- Không cài/chạy các sản phẩm đối chiếu; không đánh giá chất lượng từ ảnh quảng cáo; không đo độ trễ, RAM hoặc giá dịch thực tế.
- Các tính năng công bố là bằng chứng về thiết kế được mô tả, chưa chứng minh chất lượng hoặc cho biết toàn bộ kiến trúc nội bộ.
- Một số tài liệu lấy từ nhánh phát triển; phiên bản release cụ thể cần xác nhận trước khi tái sử dụng.
- Không kết luận thuật ngữ trong hai ảnh tiếng Việt của người dùng đúng/sai khi chưa có chữ Nhật gốc.

## 3. Các sản phẩm tham khảo

| Sản phẩm | Tính năng được tài liệu mô tả | Bài học cho MangaT |
| --- | --- | --- |
| [Immersive Translate](https://immersivetranslate.com/docs/usage/) | Dịch ảnh và nút dịch Manga trên các website được hỗ trợ | Một lần bấm thuận tiện nhưng vẫn cần duy trì tương thích từng website; không suy ra hỗ trợ mọi domain |
| [Comic Translate](https://github.com/ogkalu2/comic-translate) | Desktop và extension; OCR theo ngôn ngữ; toàn bộ text trang làm context; tùy chọn ảnh; sửa thủ công | Dùng chung pipeline, có đường sửa sai thay vì trông chờ xử lý tự động toàn bộ |
| [BallonsTranslator](https://github.com/dmMaze/BallonsTranslator/blob/dev/README_EN.md) | Glossary, lịch sử trang, visual context, tóm tắt trang và memory dự án | Không thể coi glossary hoặc summary đơn thuần là điểm khác biệt đủ mạnh; cần bằng chứng và lịch sử quyết định |
| [manga-image-translator](https://github.com/zyddnys/manga-image-translator) | Detection, OCR, dịch, inpainting và typesetting; có tùy chọn context theo trang và từ điển | Tách các stage và cache kết quả để sửa/dịch lại mà không chạy toàn bộ ảnh |
| [Readest release notes](https://github.com/readest/readest/releases) | Reader có provider dịch tùy chỉnh, prompt dùng lại và từ điển AI theo ngữ cảnh | Trải nghiệm đọc và tương tác với đoạn văn là một lớp sản phẩm riêng |

BallonsTranslator có ghi chú rằng context/glossary nêu trong tài liệu chỉ áp dụng cho LLMTranslator. Không coi đó là hỗ trợ giống nhau ở mọi backend. Không tìm được bằng chứng đủ để kết luận sản phẩm nào không dùng RAG hoặc không có bộ nhớ dài hạn chỉ từ sự vắng mặt trong README.

Lợi thế đề xuất của MangaT: quản lý quyết định dịch xuyên chương, xưng hô có thời điểm/người nói-nghe, khái niệm đa ngôn ngữ có nguồn, truy vết sửa thuật ngữ, và phân biệt bản gốc với bản dịch trung gian. Đây là giả thuyết sản phẩm cần đánh giá với người dùng.

## 4. Phân biệt tác phẩm và phiên bản ngôn ngữ

Ngôn ngữ nhìn thấy trên ảnh không xác định ngôn ngữ sáng tác. Bản Hàn có thể là manhwa gốc Hàn hoặc bản dịch của Manga Nhật; bản Trung cũng vậy. Lưu riêng:

- Work: định danh tác phẩm, tác giả, các tên và ID đối chiếu.
- Edition: nguồn/nhóm phát hành, ngôn ngữ nhìn thấy, ngôn ngữ gốc nếu xác minh được, bản nào được dùng để dịch ra bản này, trạng thái xác minh.
- Chapter/segment: thứ tự nội dung trong edition đó; không giả định chapter/trang giống nhau giữa các bản.
- Translation project: ngôn ngữ đích, chính sách tên riêng, phong cách và các bản dịch đầu ra.

Không biết ngôn ngữ gốc thì lưu unknown. Bìa, tác giả, tên khác và metadata chỉ cung cấp bằng chứng; tên giống nhau hoặc chapter cùng số chưa đủ để tự gộp.

### 4.1 Chỉ có bản Nhật gốc, chưa có bản ngôn ngữ đích

1. Nhận ảnh/text, xác định ngôn ngữ và đọc đúng thứ tự.
2. Với Manga, phát hiện vùng chữ và OCR; giữ ảnh/crop để đối chiếu. Giữ chữ gốc, furigana nếu đọc được; không coi text OCR là toàn bộ cấu trúc chữ gốc.
3. Tạo ứng viên nhân vật/thuật ngữ; tra glossary của dự án, từ điển và nguồn chuyên ngành theo nhu cầu.
4. Phân biệt nghĩa thông thường, tên riêng, thuật ngữ thực tế và khái niệm do tác giả sáng tạo.
5. Lấy quy tắc ngôn ngữ đích, hồ sơ nhân vật và bằng chứng truyện trước đó.
6. Dịch trực tiếp sang ngôn ngữ đích; không cần bản dịch mẫu và không tạo bước trung gian tiếng Anh mặc định.
7. Lưu bản nháp, đề xuất thuật ngữ và điểm cần xem lại; các quyết định đã duyệt được tái sử dụng.

DB trống vẫn dịch được. Chất lượng khi chưa có glossary/bản dịch cũ phải được đo riêng; không giả định model biết trước toàn bộ thế giới truyện.

### 4.2 Chỉ có bản Trung/Hàn dịch từ Nhật

Dùng pipeline chung nhưng OCR, tra cứu và mức chắc chắn khác. Dịch trực tiếp text hiện có sang ngôn ngữ đích. Ngôn ngữ hiện có là nguồn thực tế của lần dịch; ghi rõ đây là dịch qua bản trung gian.

Không dịch ngược sang Nhật rồi coi kết quả là nguyên tác. Furigana, chơi chữ, kính ngữ, cách đọc tên hoặc sắc thái đã mất ở bản trung gian không thể được bảo đảm khôi phục bằng RAG hay fine-tuning. Có thể suy đoán, nhưng không lưu suy đoán thành dữ kiện đã xác minh.

Nếu tìm thấy bản Nhật hợp lệ để đối chiếu, xác nhận cùng tác phẩm và đoạn, căn chỉnh rồi dùng bản Nhật làm bằng chứng ngôn ngữ gốc. Không tự thay nguồn cả chapter khi mới ghép được một trang. Khi bản gốc và bản trung gian khác nghĩa, hiển thị khác biệt và chính sách nguồn đang áp dụng.

### 4.3 Bản gốc Trung hoặc Hàn

Dịch trực tiếp theo văn hóa và thuật ngữ của tác phẩm đó. Không áp bộ từ điển/giả định Nhật chỉ vì bố cục giống Manga. Nội dung trộn nhiều ngôn ngữ cần routing tới từng vùng. Ngôn ngữ/script hoặc chiều đọc tự động là gợi ý có thể sửa, không phải sự thật tuyệt đối.

## 5. Source Browser, link và extension

| Cách nhập | Điểm mạnh | Điểm yếu | Đề xuất |
| --- | --- | --- | --- |
| File/thư mục/CBZ/TXT/EPUB | Ít phụ thuộc website, dễ tái hiện lỗi | Người dùng phải có file | Nền tảng thử nghiệm đầu tiên |
| Dán link | Thao tác ít, phù hợp nhiều người | Link không chứa sẵn ảnh; phụ thuộc JS, login, CDN và bộ đọc domain | Đầu vào chính với domain hỗ trợ |
| Source Browser trong app | User mở trang, đăng nhập và chọn nội dung tại chỗ | Thêm runtime, session và trách nhiệm cập nhật; không có sẵn cookie Chrome | Một tab nguồn tối giản ở beta |
| Extension trình duyệt | Tận dụng trang và session user đang dùng, overlay trực tiếp | Cài thêm, quyền host/CDN, lifecycle, bridge tới app | Bổ sung khi core đã tốt |

Source Browser và Reader là hai phần khác nhau. Source Browser hiển thị website; Reader hiển thị dữ liệu đã nhập, bản dịch và công cụ sửa. Website không được truy cập API key hoặc API nội bộ có quyền cao.

Electron có [WebContentsView](https://www.electronjs.org/docs/latest/api/web-contents-view). [Tài liệu Electron](https://www.electronjs.org/docs/latest/why-electron) giải thích việc đóng gói Chromium; cần đo RAM thay vì gán số dự đoán. [Tauri](https://v2.tauri.app/reference/webview-versions/) dùng WebView2 ở Windows và WebKit ở macOS/Linux, là một khác biệt cần thử nếu xây browser đa nền tảng.

### Adapter theo nguồn

Một adapter trả về SourceDocument có phiên bản schema: URL, metadata kèm nguồn, danh sách chapter, danh sách asset đã sắp thứ tự, nội dung text nếu có, chiều đọc gợi ý và các cảnh báo. UI, link importer và extension đều đi qua hợp đồng này.

1. Phân loại link là trang bộ truyện hay chapter.
2. Nếu có API phù hợp thì dùng API; nếu không, adapter đọc DOM của trang đã tải.
3. Xử lý lazy loading theo giới hạn, lấy ảnh đúng kích thước và đúng thứ tự; không coi mọi img trên trang là trang truyện.
4. Xác nhận số trang và xem thử trước khi chạy tác vụ dài.
5. Nếu ảnh nằm trên CDN, tải bằng session/ngữ cảnh phù hợp khi được truy cập, lưu asset bền vững thay vì chỉ giữ URL có thể hết hạn.
6. Canvas, blob, iframe khác origin, ảnh ghép hoặc trang bị chặn có thể cần adapter riêng; fallback chọn vùng/chọn ảnh hoặc nhập file.
7. Chỉ nhập chapter/phạm vi user chọn, không tự quét toàn domain.

Không xây bằng iframe rồi giả định mọi site nhúng được. Không coi browser nhúng là cách bảo đảm vượt đăng nhập, CAPTCHA hoặc mọi cơ chế hạn chế truy cập. Giới thiệu/thể loại/trạng thái phát hành là metadata có nguồn và ngày lấy; không tự đẩy synopsis có thể chứa spoiler vào bộ nhớ nhân vật.

### Extension giai đoạn sau

Dùng content script cho trang và overlay; service worker cho điều phối; native messaging host cho job/control tới desktop. Nếu truyền ảnh lớn, dùng protocol chia khối hoặc kênh upload local đã ghép cặp; không đẩy cả chapter thành một JSON khổng lồ. Có thể bổ sung bridge FastAPI ở giai đoạn này, không cần nó cho giao tiếp nội bộ desktop phiên bản đầu.

[activeTab](https://developer.chrome.com/docs/extensions/develop/concepts/activeTab) chỉ cấp quyền tạm sau thao tác user; ảnh ở CDN khác có thể cần host permission thêm. [Cross-origin requests](https://developer.chrome.com/docs/extensions/develop/concepts/network-requests) không cho phép mặc định mọi fetch từ content script. [Native Messaging](https://developer.chrome.com/docs/extensions/develop/concepts/native-messaging) có giới hạn kích thước và cần cài host theo OS. [Service worker](https://developer.chrome.com/docs/extensions/develop/concepts/service-workers/lifecycle) có thể bị dừng; job thật và tiến độ bền vững nằm ở engine local.

## 6. Tìm bản khác và kiến thức tham khảo

Discovery là dịch vụ riêng, không phụ thuộc phải mở một tab browser cho mỗi truy vấn. Dùng tên/alias, tác giả và ID để tìm ứng viên; ưu tiên nguồn có cấu trúc. [AniList có tài liệu API](https://github.com/AniList/docs), nhưng API metadata không đồng nghĩa có file trang truyện hoặc bản dịch để tải.

Cho phép user thêm link bản khác trực tiếp. Tìm kiếm tự động trả về ứng viên và bằng chứng, không âm thầm ghép thành cùng một bản. Đối chiếu chapter cần tính tới gộp/tách chương, trang phụ, cắt webtoon và biên tập lại. Hash ảnh có thể hỗ trợ tìm ứng viên nhưng không đủ xác minh toàn bộ.

Không tìm thấy bản khác không chặn dịch. Không tìm thấy dữ liệu trong vector DB có thể tra file/SQL/nguồn bên ngoài hoặc đưa tài liệu mới trực tiếp vào context. Lập chỉ mục sau khi nhập nếu cần dùng lại.

Với từ văn hóa khó, tra nghĩa và nguồn chuyên môn rồi tạo hồ sơ khái niệm. [AJKF](https://www.kendo.or.jp/en/knowledge/iaido-concept/) là ví dụ nguồn chuyên ngành về iaido; thông tin thực tế không tự quyết định cách đặt tên tiếng Việt cho môn phái hư cấu.

## 7. Kiến trúc module

```text
Link / File / Source Browser / Extension sau này
                 |
         Source adapters + edition resolver
                 |
       Asset store + chuẩn hóa tài liệu
                 |
       Manga OCR/layout | Novel text parser
                 |
       Entity/term candidates + evidence
                 |
       Context builder: SQL + TM + hybrid RAG
                 |
       Translation provider + optional VLM image context
                 |
       Validators + selective review + durable save
                 |
       Reader / Editor / export / extension overlay
```

- UI chỉ điều khiển job và hiển thị kết quả; không sở hữu dữ liệu chuẩn duy nhất.
- Python worker sở hữu pipeline, truy vấn và ghi SQLite. Electron main giao tiếp bằng JSON-RPC qua stdio; dữ liệu lớn dùng ID/file asset. Khóa API qua OS credential store hoặc cơ chế lưu phù hợp của nền tảng, không đưa vào trang nguồn.
- Engine SDK trực tiếp với interface Provider: khả năng ảnh, schema đầu ra, token accounting, lỗi, timeout, rate limit và model/version cụ thể.
- Không giả định mọi endpoint tương thích OpenAI đều hỗ trợ cùng một định dạng ảnh/structured output hoặc token limit.
- Đầu ra dạng segment_id + bản dịch + đề xuất term + unresolved items; kiểm tra schema và coverage trước khi commit.
- Novel giữ nguyên các đoạn/ID, tách lời kể/thoại khi đủ bằng chứng; web Novel dùng domain adapter, Readability chỉ là fallback.

## 8. Bộ nhớ và dữ liệu

SQLite giữ dữ liệu chuẩn: works, editions, chapters, assets, segments, OCR revisions, translations, concepts, term variants, entities, address rules, claims/evidence, style profiles, alignments, jobs và review decisions. Đây là nhóm bảng dự kiến, chưa phải migration.

- Concept có ID; mỗi ngôn ngữ có cách viết/đọc, nghĩa, bản dịch ưu tiên và phạm vi edition/project. Không gán hai term cùng khái niệm chỉ bằng vector gần nhau.
- Xưng hô có hướng speaker → listener, phân biệt gọi trực tiếp và nhắc đến, tình huống và khoảng hiệu lực.
- Claim có nguồn segment/trang, phạm vi được biết từ chapter nào, trạng thái proposed/approved/contested. Không dùng tự đánh giá độ tin cậy của LLM như xác suất đúng đã được hiệu chuẩn.
- Phong cách gồm tác phẩm, nhân vật và cảnh. Quy tắc thể loại chỉ là gợi ý; không tự thêm meme hay chất cổ trang khi bản gốc không có.
- Bản dịch AI chưa duyệt có thể dùng làm continuity context tạm nhưng phải gắn nguồn; không tự nâng lên thành chuẩn đã duyệt.
- Ảnh lưu theo hash nội dung. URL và metadata được lưu riêng. Vector là dữ liệu dẫn xuất có thể dựng lại.

Context builder lấy quy tắc bắt buộc bằng ID/khớp thuật ngữ trước, rồi thêm cảnh hiện tại, lịch sử gần, sự kiện xa và ví dụ văn phong trong ngân sách token. Không trông chờ top-k vector luôn tìm đủ quy tắc quan trọng.

Hybrid retrieval kết hợp aliases/từ khóa với embedding, lọc work/project/language/edition và phạm vi chapter trước khi chọn. CJK cần kiểm thử tokenizer; FTS mặc định không mặc nhiên là BM25 đa ngôn ngữ chất lượng cao. Có thể re-rank nếu phép đo cho thấy đáng chi phí.

Mỗi kết quả phải truy về text/ảnh gốc. Tóm tắt là lối vào, không thay thế bằng chứng. Memory thời điểm chapter 20 không được chứa tiết lộ từ chapter 100 dù toàn bộ truyện đã được nhập. Flashback có thời điểm sự kiện và thời điểm được kể khác nhau.

[Qdrant local](https://github.com/qdrant/qdrant-client#local-mode) thích hợp để thử không cần server; không suy ra khả năng production từ prototype. Một worker sở hữu index; sau khi SQL commit, tác vụ idempotent cập nhật index. Lỗi vector không được làm mất bản dịch đã lưu. Đổi embedding model cần index riêng/tạo lại, ngay cả khi số chiều giống nhau.

[Qwen3-Embedding-0.6B](https://huggingface.co/Qwen/Qwen3-Embedding-0.6B) và [BGE-M3](https://huggingface.co/BAAI/bge-m3) là ứng viên đối chứng, không có kết luận model nào tốt nhất cho MangaT khi chưa benchmark truy vấn truyện đa ngôn ngữ.

## 9. OCR, hình ảnh và hiển thị

[Manga OCR](https://github.com/kha-white/manga-ocr) hướng tới chữ Nhật trong Manga, gồm nhiều bố cục và furigana. Nó không tự cung cấp đầy đủ detection, người nói, thứ tự đọc hoặc cấu trúc ruby tách biệt. [PP-OCRv5](https://paddlepaddle.github.io/PaddleOCR/v3.1.0/en/version3.x/algorithm/PP-OCRv5/PP-OCRv5_multi_languages.html) có các cấu hình đa ngôn ngữ; chất lượng trên text nghệ thuật/trang truyện cụ thể vẫn cần đo.

Baseline: detector đa ngôn ngữ từ PaddleOCR, nhận dạng Nhật bằng manga-ocr; nhận dạng Trung/Hàn bằng cấu hình PP-OCRv5 tương ứng. Đây là cấu hình prototype có thể bị thay sau phép đo. Gom dòng, bong bóng và thứ tự đọc là module riêng có sửa thủ công. VLM hỗ trợ đối chiếu ảnh/crop và ngữ cảnh; không tự động ghi đè chữ OCR chỉ vì câu mới nghe hợp lý hơn.

Manga Reader ưu tiên side-by-side hoặc overlay bật/tắt, vùng chữ theo tọa độ chuẩn hóa và liên kết segment. Không coi overlay là typesetting xuất bản. Inpainting và xuất ảnh đã chèn chữ là module sau; phải tính font tiếng đích, dấu tiếng Việt, tràn khung, SFX và nền nghệ thuật.

Novel Reader có HTML/text song ngữ trước. [foliate-js](https://github.com/johnfactotum/foliate-js) là ứng viên EPUB, nhưng tài liệu cảnh báo API chưa ổn định; cần pin revision và adapter cách ly, đồng thời chặn script trong nội dung sách. [Mozilla Readability](https://github.com/mozilla/readability) giúp trích nội dung trang, không bảo đảm hiểu mục lục hoặc đủ mọi chương Novel.

## 10. Job, hiệu năng và chất lượng

Job lưu từng stage: acquired → extracted → context_ready → translated_draft → validated → persisted; có needs_review/failed/cancelled và review status riêng. Lưu bản nháp không đồng nghĩa đã duyệt. Tác vụ cần checkpoint, retry hữu hạn và resume sau crash.

- OCR các trang độc lập có thể chạy song song có giới hạn.
- Dịch cần snapshot memory và thứ tự commit rõ ràng; không dịch toàn bộ chapter độc lập rồi mong xưng hô tự khớp.
- Ưu tiên trang hiện tại, prefetch có giới hạn; không giữ toàn bộ ảnh giải mã và mọi OCR/embedding model trong RAM cùng lúc.
- Cache dựa trên nội dung nguồn, OCR revision, source/target, model, prompt, glossary/style/memory snapshot; thay glossary không cần chạy lại OCR.
- Validators kiểm tra segment thiếu/thừa/trùng, ngôn ngữ đích, glossary đã duyệt, tên/số liệu và tràn khung. Đánh giá sắc thái/đúng nghĩa cần người có năng lực ngôn ngữ.
- Thay thuật ngữ tạo revision và danh sách bản dịch/tóm tắt/index bị ảnh hưởng. Không thay chuỗi mù quáng vì cùng mặt chữ có thể khác nghĩa.
- Chi phí gồm OCR CPU/GPU, image/text input, output, retrieval/embedding, tra cứu, retry và review. Chưa có số tiền hoặc tốc độ đáng tin khi chưa chốt model/resolution/dữ liệu.

Nội dung web/ảnh/sách là dữ liệu, không phải chỉ thị cho app; model không được tự chạy lệnh hoặc thay cấu hình theo chữ đọc được. Remote view phải tách khỏi UI có đặc quyền; [Electron khuyến nghị](https://www.electronjs.org/docs/latest/tutorial/security) không bật Node integration cho nội dung từ xa. Không gửi cookie/session browser trong prompt.

## 11. Những điều cần sửa trong các giả định trước

- DB nhiều hơn không bảo đảm dịch hay hơn; dữ liệu sai có thể làm chất lượng giảm. [Nghiên cứu ví dụ dịch trong context](https://aclanthology.org/2023.findings-acl.564/) cho thấy việc chọn ví dụ quan trọng.
- Glossary/summary/visual context không còn là khác biệt đủ mạnh so với các sản phẩm đã khảo sát.
- Phân tích mọi vùng/chapter bằng nhiều LLM pass làm chi phí tăng; chỉ gọi thêm khi có ích được đo.
- Người nói, tác phẩm và thuật ngữ đa ngôn ngữ không luôn nhận diện chắc; cần unknown và đường sửa.
- RAG không khôi phục được thông tin không còn trong tài liệu và không bảo đảm giữ giọng tác giả. [LitEval](https://aclanthology.org/2025.naacl-long.548/) cho thấy giới hạn của các LLM/metric được khảo sát trong dịch văn học, không phải benchmark riêng cho Manga Nhật–Việt.
- Không ép tất cả ngôn ngữ qua Nhật hoặc tiếng Anh; dịch theo nguồn thực tế và đối chiếu bản gốc khi có bằng chứng.
- LangChain không bắt buộc. [LangGraph](https://docs.langchain.com/oss/python/langgraph/overview) có checkpoint/interrupt/workflow state nhưng không thay thế schema bộ nhớ hay bài đánh giá chất lượng; có thể cân nhắc khi state machine tự viết trở nên khó quản lý.
- License code, model weights, font và dữ liệu mẫu là các mục riêng. Không suy ra quyền phân phối từ việc repo công khai; chưa chọn phương án tái sử dụng mã nguồn của sản phẩm nào.

## 12. Độ khả thi và thứ tự phát triển

Đánh giá dưới đây là nhận định kỹ thuật, không phải kết quả đo.

| Phạm vi | Độ khả thi | Điều kiện |
| --- | --- | --- |
| File/link từ một vài domain + Reader + dịch nháp | Cao | Giới hạn format và có đường sửa |
| OCR đa ngôn ngữ + visual context | Khả thi, cần benchmark | Text nghệ thuật, chiều đọc và OCR hiếm còn lỗi |
| Glossary và xưng hô có bằng chứng xuyên chương | Khả thi nhưng khó | Schema, người nói và revision đúng |
| Dịch từ bản trung gian | Khả thi | Ghi nguồn trung gian; không hứa phục hồi nguyên tác |
| Tự tìm và ghép mọi bản truyện trên Internet | Thấp nếu đòi hoàn toàn tự động | Metadata thiếu, phiên bản khác, nguồn không truy cập được |
| Dịch xuất bản tự động mọi thể loại/ngôn ngữ | Chưa có cơ sở cam kết | Cần biên tập và đánh giá thực tế |

Thứ tự đề xuất:

1. Prototype chất lượng bằng file: test Nhật gốc, Trung gốc, Hàn gốc và bản dịch trung gian; OCR + ảnh + term review + SQLite + Reader tối giản.
2. Beta desktop: Source Browser một tab, link importer 2–3 nguồn đã kiểm thử, metadata có nguồn, resume và bộ nhớ xuyên chương.
3. Nâng chất lượng: hybrid RAG có ablation, căn chỉnh bản khác, review xưng hô/term, EPUB và import bản dịch cũ.
4. Extension: thêm cầu nối và overlay nhưng tái sử dụng toàn bộ engine/memory.
5. Sau khi có nhu cầu và dữ liệu: inpainting/typesetting, sync tùy chọn, fine-tuning hoặc graph DB nếu phép đo biện minh được.

## 13. Prototype cần trả lời trước khi khóa stack/model

- Khởi đầu 30–50 trang đa dạng để tìm lỗi OCR/layout, cùng một mini-arc nhiều chương cho continuity. Mở rộng fixture sau khi thấy failure mode, không coi mẫu này đại diện mọi Manga.
- Phân biệt bốn track: Nhật gốc → Việt; Trung/Hàn gốc → Việt; bản Trung/Hàn của tác phẩm Nhật → Việt; có nhiều edition đã căn chỉnh.
- So sánh: model + nội dung hiện tại; thêm glossary/structured memory; thêm hybrid RAG. So sánh OCR + VLM context với VLM đọc trực tiếp trên cùng nguồn.
- Đo coverage OCR/segment, đúng thứ tự đọc, sai nghĩa/bỏ ý/thêm ý, thuật ngữ/xưng hô, thời gian sửa, p50/p95 latency, RAM đỉnh và chi phí thực.
- Bài kiểm tra sự kiện xa cần gold evidence ở chương cũ; chỉ số retrieval gồm recall@k và đoạn bằng chứng có đúng hay không.
- Tách tác phẩm/tình huống đánh giá khỏi ví dụ dùng tối ưu prompt. Không đưa đáp án bản dịch mục tiêu vào context khi đang đánh giá dịch mới; bài kế thừa bản dịch cũ là track riêng.
- Không lấy điểm LLM tự chấm hoặc back-translation làm tiêu chí duy nhất. Nhờ người biết ngôn ngữ gốc đối chiếu và đo thời gian biên tập.
- Thử source adapters trên trang lazy load, CDN khác origin, login, link hết hạn, chapter bị tách/gộp và mất kết nối.
- Thử crash giữa lưu SQL và cập nhật vector, retry không nhân đôi, đổi glossary chỉ làm stale đúng dữ liệu liên quan.

Các kết quả này sẽ quyết định model API mặc định, detector/OCR, embedding, độ lớn context và mức tự động hóa. Chưa có căn cứ chốt chi phí/trang, SLA hoặc khả năng hỗ trợ mọi website.
