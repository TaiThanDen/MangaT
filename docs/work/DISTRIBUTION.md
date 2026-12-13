# Bộ cài MangaT cho Windows và Ubuntu

Trạng thái **Đề xuất**. Phạm vi beta là Windows 11 và Ubuntu Desktop 24.04/26.04 LTS trên x86-64, với CPU làm cấu hình mặc định. Chỉ đưa phiên bản hệ điều hành lên trang tải sau khi đã thử trên máy sạch. Cách cài prototype Linux hiện tại nằm trong [hướng dẫn cài](../INSTALL.md).

## Người đọc tải và mở app

| Hệ điều hành | Tải và cài | Mở sau khi cài |
| --- | --- | --- |
| Windows | Bấm **Tải cho Windows**, mở `MangaT-Setup-x64.exe` và chọn **Cài đặt**. Dùng Inno Setup ở chế độ cài theo tài khoản. | Có mục **MangaT** trong Start Menu. Tùy chọn **Tạo biểu tượng trên Desktop** bật sẵn khi cài lần đầu. Có nút **Mở MangaT** khi cài xong. |
| Ubuntu | Bấm **Tải cho Ubuntu**, mở `mangat_amd64.deb` bằng trình cài gói nếu bản Ubuntu hỗ trợ. Từ thư mục đã tải, có thể chạy `sudo apt install ./mangat_amd64.deb`. | Tìm **MangaT** trong danh sách ứng dụng và ghim vào Dock nếu muốn. Gói cài đặt mục `.desktop` cùng icon và gỡ chúng qua trình quản lý gói. |

Hai nút tải đặt ở đầu README tiếng Việt và tiếng Anh, trỏ vào cùng bản ổn định trên [GitHub Releases của MangaT](https://github.com/TaiThanDen/MangaT/releases). Ghi tên phiên bản, kiến trúc và dung lượng tải từ sản phẩm build. Chỉ bật nút sau khi file thật đã được kiểm tra và phát hành. Dùng tên file cố định cho mỗi nền tảng để đường dẫn tải bản mới nhất ổn định. [GitHub Releases](https://docs.github.com/en/repositories/releasing-projects-on-github/about-releases) · [Shortcut trong Inno Setup](https://jrsoftware.org/inno-setup/documentation/topic_iconssection.htm) · [Định dạng mục ứng dụng Linux](https://specifications.freedesktop.org/desktop-entry/latest/)

Sau khi manifest được chấp nhận vào kho WinGet, bổ sung `winget install --id TaiThanDen.MangaT --exact --source winget`. ID này là dự kiến. Với Ubuntu, lệnh `apt install` ở trên dùng file đã tải từ GitHub. Có thể cân nhắc kho APT ký số nếu sau beta cần cài và nâng cấp trực tiếp qua APT. [Lệnh WinGet install](https://learn.microsoft.com/en-us/windows/package-manager/winget/install)

## Đóng gói và cập nhật

1. Build cả hai bộ cài từ cùng commit gắn tag trong `TaiThanDen/MangaT`. GitHub hiện có mã Qt dưới `runtime/` trên nhánh `main` của repo này. Fork `TaiThanDen/manga-translator-ui` có workflow dành cho các archive Windows portable nhiều phần. Dùng lại phần bootstrap Python/Qt và nhóm CPU đã khóa, rồi build installer từ checkout sạch. Trên Ubuntu, đóng gói runtime độc lập hoặc build lại bằng cấu hình PyInstaller CPU, thử thư viện hệ thống của cả hai bản Ubuntu. [Mã Qt trên GitHub](https://github.com/TaiThanDen/MangaT/tree/main/runtime) · [Workflow portable trong fork](https://github.com/TaiThanDen/manga-translator-ui/blob/main/.github/workflows/build-and-release.yml)
2. Đóng gói đủ thư viện để mở app và đọc ảnh có sẵn trên máy sạch. Tải model OCR/xóa chữ khi chức năng cần chúng và hiện tiến độ, dung lượng nếu biết và nút thử lại. Trên Ubuntu, kiểm tra lần chạy đầu có thể tạo và ghi thư mục model trong dữ liệu của tài khoản. Giữ cài Chrome companion và cấu hình khóa dịch ở các luồng tùy chọn. Lập danh mục thành phần, giấy phép và mã nguồn tương ứng của gói build trước khi phát hành. Loại dữ liệu truyện, khóa API, phiên trình duyệt và DB khỏi đầu vào đóng gói.
3. Tách dữ liệu ghi được khỏi thư mục cài. Kiểm tra đường dẫn cho `.env`, cấu hình và cache model vì runtime hiện đặt một phần trạng thái cạnh mã hoặc executable. Dùng thư mục dữ liệu theo tài khoản, giữ đường dẫn thư viện mà người dùng đã chọn và có bước nhập cấu hình cũ với xác nhận. Trình gỡ chỉ xóa file và shortcut do bộ cài sở hữu. Đặt launcher và định danh gói ổn định qua các phiên bản.
4. Tạo bản nháp GitHub Release, đính kèm hai bộ cài và `SHA256SUMS.txt`, rồi thử tải lại và kiểm tra hash. Kiểm tra chữ ký Authenticode của bản Windows và công khai trạng thái ký cho người tải. Đo kích thước bản CPU so với giới hạn tệp GitHub trước khi chốt định dạng. Khi cả hai gói qua kiểm tra, công bố cùng một phiên bản. Cấu hình trình báo cập nhật trong bản đóng gói đọc đúng repo `TaiThanDen/MangaT` và bỏ qua draft hoặc prerelease khi ở kênh ổn định. [Giới hạn GitHub Releases](https://docs.github.com/en/repositories/releasing-projects-on-github/about-releases#storage-and-bandwidth-quotas)

## Kiểm tra trước khi bật nút tải

| Trường hợp | Kết quả cần có |
| --- | --- |
| Windows 11 x64 sạch | Mở file cài bằng tài khoản thường, chạy từ Start Menu và Desktop có đường dẫn tài khoản chứa dấu hoặc khoảng trắng, rồi gỡ qua Installed apps. |
| Ubuntu Desktop 24.04 và 26.04 x64 sạch | Cài gói bằng APT từ file tải, tìm và mở MangaT từ danh sách ứng dụng. Thử cả trình cài đồ họa nếu hướng dẫn beta cung cấp luồng đó. |
| Lần mở đầu | Tạo thư viện và đọc ảnh mẫu local khi máy chưa có Git, Python, `uv`, Chrome companion, khóa API hay model OCR. |
| Cài lại, nâng cấp, gỡ, cài lại | Một mục MangaT trên menu. Chương đã lưu, tiến độ đọc và đường dẫn thư viện còn dùng được sau các bước này. |
| Mất mạng hoặc hủy | Cài đặt báo lỗi rõ nếu thiếu phụ thuộc. Có thể cài lại. Phiên cài thất bại chưa tạo shortcut hoạt động sai và không thay mục mở app của phiên bản cũ còn dùng được. |
| Bản phát hành và cập nhật | Hai nút trỏ đúng asset và tên file, hash khớp, kênh ổn định bỏ qua bản thử. WinGet cài và nâng cấp cùng bộ cài khi manifest đã được duyệt. |
| Cập nhật từ popup | Cài bản có updater rồi phát hành một phiên bản mới hơn cùng bộ cài đúng nền tảng và SHA-256 của asset GitHub. Kiểm tra tiến độ tải, hủy và thử lại, từ chối gói sai hash, giữ dữ liệu khi nâng cấp, và tự mở bản mới sau khi cài. Thử từ chối xác thực trên Ubuntu và xác nhận bản đang cài mở lại được. |
