# DATA-RESEARCH-001 — tuyển chọn và staging dữ liệu

Ngày kiểm tra: 2026-11-17. **Đã thực hiện:** tải nguồn thật, tạo staging ngoài Git và sàng lọc bằng code. **Chưa thực hiện:** connector ứng dụng, DB ứng dụng, OCR, model dịch, đánh giá song ngữ hay phát hành knowledge pack. Báo cáo này là bằng chứng nghiên cứu; [decision register](../decisions/DECISIONS.md) vẫn quyết định trạng thái sản phẩm.

## Kết quả có thể dùng tiếp

Đã tạo **471 bản ghi chuẩn hóa**, từ 9 tập dữ liệu/nguồn thực tế. Có **24 file tải thành công** kèm URL, thời điểm UTC, HTTP status, kích thước, SHA-256 và header phiên bản nếu máy chủ cung cấp. Không có bản ghi nào được human-approved. Tổng dung lượng file staging ở snapshot đầu là **17.893.598 byte** (khoảng 17,06 MiB), gồm script/schema/inventory; lưu trong `reports/final-summary.json`.

| Nguồn đã tải | Dung lượng tải byte | Đã parse toàn bộ | Mẫu chuẩn hóa |
| --- | ---: | --- | ---: |
| JMdict_e | 10.603.352 | 219.135 entry XML; ID duy nhất | 99 |
| CC-CEDICT | 3.985.367 | 125.423 entry; 0 dòng lỗi cú pháp | 59 |
| Tatoeba Korean detailed | 306.516 | 15.970 câu, ID duy nhất, đều khai báo `kor` | 100 |
| OPUS–Tatoeba Nhật–Việt | 61.570 | 1.730 cặp | 50 |
| OPUS–Tatoeba Hàn–Việt | 7.438 | 32 cặp | 32 |
| OPUS–Tatoeba Mandarin–Việt | 23.205 | 461 cặp | 50 |
| UD Korean GSD test | 1.327.322 | 989 câu; 0 dòng token sai số cột | 50 |
| Wikidata manga Q28667972 | 521.795 | 1 entity JSON | 1 |
| Aozora, card 456 | 124.623 | 458 block không rỗng trong `main_text` | 30 |

Dung lượng trên là file tải của từng mẫu/export, không phải dự báo dung lượng toàn nguồn. Chưa xác minh kích thước toàn bộ MangaDex, KRDICT hoặc các thư viện truyện. Mẫu từ điển lấy 50 entry đầu và các entry khớp tập thuật ngữ/xưng hô nhỏ; các nguồn khác lấy đầu tập, nên không đại diện ngẫu nhiên cho chất lượng toàn nguồn.

## Nguồn, quyền và mức phù hợp

[Catalog JSONL](research-001-catalog.jsonl) ghi 13 ứng viên với URL chính chủ, loại, ngôn ngữ, format, kích thước tải nếu có, quyền, kết quả truy cập và khuyến nghị. Không chứa nội dung truyện/corpus. `null` có nghĩa chưa xác minh, không phải miễn quyền.

| Ứng viên / bằng chứng chính chủ | Quyền và truy cập đã kiểm tra | Phạm vi và hạn chế |
| --- | --- | --- |
| [JMdict / EDRDG](https://www.edrdg.org/edrdg/licence.html) | Export Nhật–Anh gzip/XML công khai; CC BY-SA 4.0, ghi nguồn, giữ notices và quy trình cập nhật. Các thành phần ngôn ngữ khác cần xem quyền riêng. | Dùng tra nghĩa/readings, không thay thế quy ước của tác phẩm. Cộng đồng biên tập; chưa chứng minh người/AI cho từng entry. Không có bản dịch văn học Việt. |
| [CC-CEDICT](https://cc-cedict.org/wiki/) | Bulk gzip UTF-8 do dự án dẫn tới MDBG; header tải thật xác nhận CC BY-SA 4.0, bản 2026-11-16. Chỉ tải export, không scrape truy vấn từ điển. | Mandarin phồn/giản–Anh; giữ đa nghĩa, pinyin. Cộng đồng gửi và editor kiểm tra; không chứng nhận mọi entry do người viết. Không áp đặt tiếng Anh làm pivot dịch. |
| [Tatoeba export và điều kiện](https://en.wiki.tatoeba.org/articles/show/using-the-tatoeba-corpus) | Bzip2/TSV Hàn có ID, contributor, ngày sửa. Câu mặc định CC BY 2.0 FR; phải giữ attribution và xử lý license ngoại lệ nếu gặp. Không tải audio. | Câu cộng đồng, có thể là bản dịch; nguyên ngữ và người/AI chưa rõ. Thiếu context truyện và translation links; dùng kiểm tra nhập liệu, không xác nhận fidelity. |
| [OPUS API — ja–vi](https://opus.nlpl.eu/opusapi/?corpus=Tatoeba&source=ja&target=vi&preprocessing=moses&version=latest) | API trả version `v2026-07-08`; ZIP Moses ja–vi, ko–vi, cmn–vi đều tải thành công. README/LICENSE trong cả ba archive ghi CC BY 2.0 FR. | Khớp số dòng chỉ là alignment do provider cung cấp. Export không giữ ID câu/contributor Tatoeba; cần bổ sung truy vết trước phát hành. Không biết hướng dịch gốc; không mặc định dòng bên trái là nguyên tác. |
| [UD Korean GSD](https://github.com/UniversalDependencies/UD_Korean-GSD) | CoNLL-U UTF-8, CC BY-SA 4.0 theo LICENSE đã lưu; README mô tả annotation/chuyển đổi. Snapshot nhánh master được cố định bằng SHA-256 local. | Fixture đơn ngữ cho parse/token/ID, không phải corpus Hàn–Việt hay benchmark dịch văn học. Không tải toàn treebank. |
| [Wikidata Q28667972](https://www.wikidata.org/wiki/Q28667972), [quyền](https://www.wikidata.org/wiki/Wikidata:Licensing) | Structured entity JSON thuộc CC0; revision `2570742051` đã lưu. Chính sách HTML là tài liệu riêng, không gán CC0 cho toàn trang. | Metadata manga, không có trang chương. Phân biệt manga series với franchise Q673. Community statement có thể thiếu nguồn; không tự merge theo tên hoặc coi description là canon. |
| [Aozora card 456](https://www.aozora.gr.jp/cards/000081/card456.html), [quy tắc](https://www.aozora.gr.jp/guide/kijyunn.html) | XHTML Shift_JIS và card/điều kiện tải thật. Nhánh tác phẩm hết quyền trong quy tắc cho phép dùng lại; metadata card có CC BY 4.0 riêng. Chưa duyệt phát hành ở mọi lãnh thổ. | Novel Nhật của Miyazawa Kenji, nhập/soát bởi tình nguyện viên; bản Shincho cụ thể, khác edition khác. Giữ ruby trong raw; mẫu text bỏ readings nhưng ghi rõ phép biến đổi. Không có đối bản Việt để đánh giá dịch. |
| [MangaDex policy](https://gitlab.com/mangadex-pub/mangadex-api-docs/-/blob/main/index.md) | Tải được policy Markdown chính chủ: API công khai, yêu cầu credit MangaDex/nhóm và tôn trọng yêu cầu gỡ, hạn chế quảng cáo/dịch vụ thu phí. Chưa xác minh giấy phép phân phối từng tác phẩm. | API tồn tại. Ping, một truy vấn metadata safe và OpenAPI đều bị connection reset; không có response metadata/page thành công. Chưa chứng minh endpoint/rate limit hiện hành hay connector chạy được. |
| [NIKL KRDICT API tiếng Việt](https://krdict.korean.go.kr/vie/openApi/openApiInfo), [đăng ký/quyền](https://krdict.korean.go.kr/vie/openApi/openApiRegister) | Lưu được docs/terms; XML API cần key. Tài liệu chỉ rõ `translated=y`, `trans_lang=7` cho Việt. Text mặc định CC BY-SA 2.0 KR, multimedia có quyền riêng. Chưa xin key/chưa gọi API dữ liệu. | Nguồn Hàn–Việt ưu tiên tiếp theo. Là từ điển chính thức, không mặc nhiên là TM văn học đã duyệt; xuất xứ người/AI từng mục chưa kiểm tra. |
| [AJKF — iaido](https://www.kendo.or.jp/en/knowledge/iaido-concept/) | Đọc được trang chính chủ bằng công cụ web; HTML, Nhật/Anh. Chưa xác minh quyền đóng gói toàn nội dung; chưa tải pack. | Nguồn giải thích chuyên ngành, chỉ lưu link/ghi chú nghiên cứu trong catalog. Nghĩa kỹ thuật của thế giới thực không quyết định cách tác giả dùng trong truyện. |
| [FLORES hiện hành](https://huggingface.co/datasets/facebook/flores/blob/main/README.md) | Dataset card hiện yêu cầu gate và điều kiện evaluation-only/no training, hạn chế chuyển giao bên cạnh CC BY-SA 4.0. Không tải, không vòng qua gate bằng mirror cũ. | Có ích cho một job đánh giá riêng nếu chấp nhận đúng điều kiện; loại khỏi nguồn RAG/TM tự động của đợt này. Không lấy benchmark làm memory dịch. |

## Kiểm tra truy cập và giới hạn tích hợp

Sandbox ban đầu báo lỗi DNS với cả ba host thử. Khi dùng luồng quyền của công cụ để truy cập mạng trực tiếp, JMdict/Tatoeba và các export khác tải được. Tatoeba từng timeout ở lần probe, sau đó tải thành công; không ghi nó là nguồn vĩnh viễn không truy cập được.

MangaDex vẫn bị reset ở `/ping`, `/manga?limit=1&contentRating[]=safe` và `/docs/static/api.yaml`, kể cả ngoài sandbox. Có lỗi được ghi trong manifest và policy được tải riêng. Không dùng proxy né chặn, không tự tạo tài khoản, không đổi thành kết luận API không tồn tại. Chi tiết tích hợp cần kiểm thử lại ở môi trường có thể kết nối; chưa dùng rate-limit từ tài liệu cũ như cam kết hiện hành.

OPUS API với `zh` không có kết quả; truy vấn `cmn` trả export Mandarin–Việt hợp lệ. Điều này là khác biệt mã nguồn dữ liệu, không phải bằng chứng không có corpus tiếng Trung. Chưa gọi API KRDICT vì job không có key được cấp. Không chọn provider/model, tải model weights, hay kiểm tra giá trị credentials trong máy.

## Staging và hợp đồng bản ghi

Thư mục ngoài repo mang task ID `DATA-RESEARCH-001`, nằm dưới `MangaT-data` trên ổ local người dùng chỉ định. Không lưu đường dẫn riêng của máy vào repo. Cấu trúc:

```text
DATA-RESEARCH-001/
  raw/                         # export/asset nguồn không sửa
  normalized/records.jsonl      # 471 bản ghi ứng viên
  manifests/acquisitions.jsonl  # thành công, thất bại, byte cap, HTTP và hash
  manifests/files.jsonl         # inventory file cùng SHA-256
  evidence/                    # terms, docs, API discovery, README/LICENSE
  reports/                     # storage-check, validation, final-summary
  tools/                       # script one-off, không phải app connector
```

[JSON Schema v1](research-001-record.schema.json) mô tả envelope nghiên cứu, không phải migration của [DB ứng dụng](../architecture/DATA_MODEL.md). Schema cố ý chỉ cho trạng thái screened, chưa duyệt; không dùng nguyên nó để biểu diễn một quy trình approval tương lai.

| Nhóm field | Ý nghĩa |
| --- | --- |
| `record_id`, `source_id`, `kind`, `schema_version` | ID có namespace, phân biệt lexical/sentence/pair/metadata/Novel |
| `content` | Payload theo loại; ngôn ngữ khai báo riêng; pair có hai text và trạng thái alignment |
| `provenance` | URL, thời điểm UTC, raw path tương đối, SHA-256, locator ID/dòng/revision, creator origin |
| `original_language` | Tách khỏi ngôn ngữ text; để unknown nếu không có bằng chứng đã chuẩn hóa, tuyệt đối không suy từ hướng pair/back-translation |
| `rights` | License/điều kiện gốc; `distribution=not_released` |
| `review` | `screened_only`, `human_approved=false`, semantic assessment chưa chạy, flags hạn chế |
| `scope` | Work/project/known-from chưa gán nếu chưa có evidence; không tự coi là global memory |

Acquisition manifest v1 gồm `run_id`, `source_id`, URL, timestamp, path tương đối, byte limit, status; khi thành công có byte count/hash/header, khi thất bại có loại lỗi/message. Có thể nối thêm event cho đợt sau, không ghi đè thành một lần thành công giả. Script tải giới hạn số file, tối đa ba kết nối và cap mỗi file; giữ file hoàn tất để tiếp tục ở mức file. **Chưa hỗ trợ resume theo byte**; không bật tải không giới hạn. Tổng cap của các yêu cầu đã cấu hình dưới 40 MiB. Không giải nén ZIP ra đường dẫn do archive quyết định.

## Kết quả kiểm tra chất lượng

Đã chạy code parse XML, gzip/CEDICT, bzip2/TSV, ZIP/Moses, CoNLL-U, Wikidata JSON và HTML Shift_JIS. Đã đọc lại JSONL, kiểm tra ID bản ghi duy nhất, và đối chiếu 24 SHA-256 với file đã lưu. Hash phát hiện thay đổi so với snapshot local, không chứng minh nguồn không có lỗi.

Cả 471 bản ghi cũng đã qua JSON Schema Draft 2020-12 với kiểm tra format URI/date-time. Inventory cuối đợt kiểm tra lại 41 file, loại trừ chính inventory và summary để tránh hash tự tham chiếu. SHA-256 của `normalized/records.jsonl`: `067aee7f64ca21313b28809f02ace3c8dc73d88606d3535b09df9a93591635e5`. Các kiểm tra này độc lập với chất lượng dịch.

Cả ba corpus song ngữ có số dòng hai phía bằng nhau, 0 cặp rỗng, 0 cặp trùng hoàn toàn trong từng archive. Mọi câu phía nguồn đều có script tương ứng. Với Nhật–Việt, 1.729/1.730 dòng đích có chữ Latin; dòng còn lại phải giữ cờ rà soát, không tự xóa hay coi sai nghĩa. Đây là heuristic Unicode, không phải bộ nhận diện ngôn ngữ đầy đủ. Chưa kiểm tra duplicate gần nghĩa hoặc xuyên nguồn.

JMdict có 219.135 ID duy nhất. CC-CEDICT không có entry trùng hoàn toàn, nhưng nhiều nghĩa cùng headword vẫn hợp lệ. Tatoeba Korean có 15.970 ID duy nhất, 0 câu trùng text; chưa đối chiếu với UD hoặc đối bản khác. Ngày tạo `\N` được giữ null thay vì bịa ngày.

**Chưa chạy** LLM judge, dịch thử, OCR, đánh giá fidelity bằng người song ngữ hoặc kiểm tra context xuyên chương. Job chưa cấu hình provider dịch/evaluator; khả năng viết báo cáo của agent không được tính là pipeline đánh giá. Có source và target trong Moses vẫn chưa chứng minh đó là nguyên tác và bản dịch tương ứng đúng nghĩa. Không có điểm chất lượng tự đặt hoặc human approval.

## Quyết định sử dụng và bước tiếp

- **Dùng ngay trong nghiên cứu:** JMdict/CC-CEDICT làm tra cứu lexical có nguồn; Wikidata làm identity candidate; UD/Tatoeba Hàn làm fixture parse; Aozora làm fixture Novel có edition/ruby. Không ghi đè lựa chọn thuật ngữ của dự án.
- **Cần thẩm định thêm:** ba tập pair OPUS; bổ sung ID câu/contributor, kiểm tra hướng gốc, nghĩa, split/merge và xưng hô bởi người song ngữ. KRDICT cần key do người dùng cấp theo luồng riêng; không bắt buộc để tiếp tục staging.
- **Chưa đưa vào sử dụng:** MangaDex content do chưa tải được/thiếu quyền từng edition; AJKF chỉ làm link tham khảo; FLORES loại khỏi reference RAG/TM của đợt này. Loại mọi dữ liệu không rõ nguồn/quyền, target-only bị gắn nhãn faithful, hay bản dịch AI bị gắn human-approved.

Giữ local toàn bộ raw, normalized, evidence, script và inventory của đợt này. Có thể đưa công khai **báo cáo, schema, catalog metadata tự viết** hiện có trong repo. Wikidata CC0 và lexical CC BY-SA là ứng viên pack sau khi đóng đủ attribution/license/update process; chưa phát hành. OPUS thiếu attribution cấp câu nên giữ local; manga/Novel không tự xuất bản chỉ vì tải được. Không có community pack đã duyệt. Phần bổ sung provenance dưới đây giảm khoảng trống truy vết cho mẫu Hàn–Việt nhưng không thay đổi quyết định chưa phát hành.

Khoảng trống: fixture ảnh Manga có quyền tái sử dụng và ground truth vùng chữ/reading order, đối bản văn học Nhật/Trung/Hàn–Việt có context chương, nguồn xưng hô/văn hóa Trung/Hàn, glossary/TM do người đóng góp có giấy phép và evidence. Chưa thu được ảnh truyện; text Novel/câu rời không đủ để đo OCR/typesetting. Đợt tiếp theo nên ưu tiên quyền fixture và context thay vì tăng số lượng tải.

## Ổ local và ranh giới an toàn

Kiểm tra read-only bằng `findmnt`, `lsblk`, `df`, danh sách thư mục và quyền. Góc nhìn sandbox ban đầu báo hai phân vùng read-only; ngoài sandbox, ổ OCBOOT thực tế đã mount **rw**. Đã tạo/đọc lại/xóa một file probe trong staging thành công bằng quyền công cụ. Không cần remount, format, sửa partition hay xóa dữ liệu cũ.

Phân vùng đích FAT32 4 GiB còn khoảng 3,15 GiB trống lúc tạo staging, đủ cho đợt nhỏ này; giới hạn mỗi file FAT32 không ảnh hưởng các file đã tải. Phân vùng lớn khác có dữ liệu backup nhưng chưa được dùng. Không chọn ổ hệ thống hoặc suy tên thiết bị chỉ từ nhãn. Chi tiết device/UUID/mount/path chỉ lưu trong báo cáo local và trả trực tiếp cho người dùng.

## Bổ sung cùng ngày — enrichment-v1

Sau yêu cầu tiếp tục, đã tải thêm **5 file / 665.589 byte**: XML alignment Nhật–Việt (17.318), Hàn–Việt (509), Mandarin–Việt (4.470), export Tatoeba Vietnamese detailed (641.511), và TMX Hàn–Việt (1.781). Giữ nguyên 471 bản ghi/snapshot/hash đầu; revision mới nằm trong `enrichment-v1/`, có manifest riêng. Đây là làm giàu bằng chứng cho cùng dữ liệu, không cộng thành 603 bản ghi độc lập.

Đã parse 33.328 dòng TSV Việt có ID và contributor; join theo ID rồi kiểm tra text với snapshot Moses. Không dùng text gần giống để tự gán ID. Suffix thập phân trong ID segment OPUS được giữ nguyên; base ID chỉ là candidate cho Tatoeba và chỉ được xác minh khi text khớp. Nhiều segment của OPUS có thể cùng thuộc một câu Tatoeba, nên cardinality dưới đây là **segment OPUS**, không phải số câu nguyên tác.

| Cặp | Tổng cặp | Segment 1:1 | Segment 1:n | Text Việt khớp exact với ID hiện tại | Text khác | ID không tìm thấy |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Nhật–Việt | 1.730 | 1.655 | 75 | 1.726 | 3 | 1 |
| Hàn–Việt | 32 | 30 | 2 | 31 | 1 | 0 |
| Mandarin–Việt | 461 | 453 | 8 | 460 | 1 | 0 |

Nhật–Việt có 60 link 1:2, 11 link 1:3, 2 link 1:4 và 2 link 1:9. Vì vậy nhãn `relation=1:1` theo dòng Moses của snapshot ban đầu chỉ mô tả cách serialize từng dòng, chưa mô tả đúng segment alignment. **132 bản ghi pair mẫu** đã có revision cập nhật cardinality, danh sách segment ID, file/linkGrp/link ID, hash và kết quả đối chiếu. Bản cũ giữ nguyên để truy vết; dùng revision mới khi nghiên cứu alignment.

Phía Hàn: **32/32** source text khớp đúng ID trong export Korean detailed đã tải trước; **31/32** cặp khớp exact hai phía và có contributor hai phía, đủ cho nghiên cứu provenance. Cặp còn lại bị giữ cờ thay đổi text. Chưa tải detailed export Nhật/Mandarin nên source ID của hai tập đó vẫn là provider candidate, chưa chứng nhận danh tính từng câu. Không suy tác giả text là dịch giả, không suy hướng dịch hoặc original language từ ID/ngày tạo. TMX và Moses Hàn–Việt khớp cả 32 cặp; đây là kiểm tra serialization cùng provider, không phải đối chứng chất lượng độc lập.

Hàng đợi kiểm tra khác biệt giữ theo cặp/dòng: ja–vi 33, 331, 953, 1687; ko–vi 29; cmn–vi 33. Có 6 lượt xuất hiện nhưng chỉ 5 ID Việt khác nhau; ID 5695 xuất hiện trong hai cặp ngôn ngữ. Không ghi đè text snapshot bằng text hiện tại. Dòng ja–vi 1730 từng bị heuristic thiếu Latin vẫn là một vấn đề riêng; khớp ID không tự xóa cờ ngôn ngữ.

Đã chạy lại SHA-256 cho **29 file tải**, kiểm tra parse và số link XML bằng số dòng Moses, đối chiếu TMX Hàn và validate **132 revision** bằng JSON Schema Draft 2020-12. Artifact `reports/alignment-audit.jsonl` giữ kết quả từng cặp trong toàn bộ 2.223 cặp, còn `normalized/pair-revisions.jsonl` giữ mẫu làm giàu. Chưa chạy đánh giá semantic/LLM hoặc human review; 0 bản ghi human-approved, không có pack phát hành. Nguồn export và ID/contributor giúp attribution, không chứng minh nội dung không có lỗi hoặc đủ quyền phát hành ở mọi trường hợp.

Các URL alignment chính chủ được lưu trong [catalog](research-001-catalog.jsonl), ví dụ [XML Hàn–Việt OPUS](https://object.pouta.csc.fi/OPUS-Tatoeba/v2026-07-08/xml/ko-vi.xml.gz) và [export Vietnamese detailed](https://downloads.tatoeba.org/exports/per_language/vie/vie_sentences_detailed.tsv.bz2). Giữ script, schema, inventory và thống kê byte cuối revision ở local; không đưa nội dung câu, contributor hay corpus vào repo. Tổng file staging sau bổ sung: **20.897.761 byte** (khoảng 19,93 MiB). Đã kiểm tra lại 41 file snapshot đầu không thay đổi và 55 entry trong inventory mới; inventory loại trừ chính nó và summary cuối để tránh tự tham chiếu.
