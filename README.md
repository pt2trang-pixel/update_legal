# Theo dõi pháp luật đất đai, quy hoạch, xây dựng

Trang web tĩnh chạy miễn phí trên GitHub Pages, tự lấy văn bản mới từ vanban.chinhphu.vn mỗi sáng.

## Đưa lên GitHub

1. Đăng nhập github.com, chọn **+ > New repository**. Đặt tên `theo-doi-phap-luat`, chọn **Public**, bấm **Create repository**.
2. Vào **Settings > Pages**, mục **Source** chọn **GitHub Actions**. Làm bước này trước khi tải mã lên.
3. Về trang kho, bấm **uploading an existing file**. Giải nén tệp zip, mở thư mục `theo-doi-phap-luat`, kéo toàn bộ nội dung bên trong vào trình duyệt rồi bấm **Commit changes**.
4. Kiểm tra kho đã có `.github/workflows/cap-nhat.yml` chưa. Máy Mac thường ẩn thư mục này. Nếu thiếu: **Add file > Create new file**, nhập đúng tên `.github/workflows/cap-nhat.yml`, dán nội dung tệp cùng tên, rồi commit.
5. Vào thẻ **Actions > Cập nhật và xuất bản > Run workflow** để chạy lần đầu.
6. Khi có dấu tích xanh, mở `https://TEN-TAI-KHOAN.github.io/theo-doi-phap-luat/`.

## Cấu trúc

| Tệp | Nội dung | Ai sửa |
|---|---|---|
| `web/data/van-ban.json` | Danh mục đã kiểm tra, có ngày hiệu lực | Người phụ trách |
| `web/data/so-sanh.json` | Nội dung so sánh luật mới, luật cũ | Người phụ trách |
| `web/so-sanh.html` | Trang so sánh | Khi cần |
| `web/data/tu-dong.json` | Văn bản hệ thống tự ghi nhận | Hệ thống |
| `scripts/tu_khoa.json` | Từ khóa lọc theo lĩnh vực | Người phụ trách |
| `scripts/cap_nhat.py` | Mã lấy dữ liệu | Khi nguồn đổi giao diện |
| `web/index.html` | Giao diện | Khi cần |
| `.github/workflows/cap-nhat.yml` | Lịch chạy và xuất bản | Khi đổi giờ |

## Xác nhận một văn bản "Chờ kiểm tra"

1. Mở văn bản gốc, đọc điều khoản hiệu lực và chuyển tiếp.
2. Mở `web/data/van-ban.json` trên GitHub, bấm biểu tượng bút chì.
3. Thêm một mục ngay sau dấu `[` đầu tệp, giữ dấu phẩy ở cuối:

```json
  {
    "so_hieu": "SỐ HIỆU",
    "ten": "TÊN VĂN BẢN",
    "loai": "Nghị định",
    "co_quan": "Chính phủ",
    "linh_vuc": ["Đất đai"],
    "ngay_ban_hanh": "2026-12-22",
    "ngay_hieu_luc": "2027-02-01",
    "ngay_het_hieu_luc": null,
    "nguon": "https://...",
    "ghi_chu": "",
    "moc_khac": [{ "ngay": "2027-07-01", "noi_dung": "Mô tả mốc" }]
  },
```

4. Bấm **Commit changes**. Trang tự cập nhật; mục cùng số hiệu trong danh sách tự động sẽ được thay bằng mục này.

Nhập sai cú pháp hoặc sai ngày thì bước kiểm tra báo lỗi và trang giữ nguyên bản cũ.

## Đổi giờ chạy

Sửa dòng `cron` trong `cap-nhat.yml`. GitHub dùng giờ UTC, chậm hơn Việt Nam 7 giờ: `23 0 * * *` là 07:23. GitHub có thể chạy trễ khi đông tải.

## Khi có lỗi

- **Báo lỗi ở bước "Lấy văn bản mới":** nguồn không phản hồi, chặn máy chủ GitHub hoặc đổi giao diện. Trang giữ dữ liệu cũ và hiện cảnh báo.
- **Lỗi ở bước "Xuất bản":** kiểm tra lại Settings > Pages > Source đã là GitHub Actions.
- **Lỗi ở bước "Lưu dữ liệu":** Settings > Actions > General > Workflow permissions, chọn Read and write permissions.

## Lưu ý

Trang và kho Public ai cũng xem được. Không đưa thông tin dự án, hợp đồng hay ý kiến pháp lý nội bộ vào đây.

## Trang so sánh luật

Nội dung nằm trong `web/data/so-sanh.json`. Mỗi luật có hai danh sách: `so_sanh` (từng chủ đề) và `chuyen_tiep` (tình huống nào áp dụng luật nào).

- `nguon` của mỗi bên: `chinh_thuc` (đã đọc bản chính thức), `toan_van` (toàn văn trên trang tra cứu), `phan_tich` (bài phân tích), `tai_lieu_bo` (tài liệu của Bộ Xây dựng), `chua` (chưa đối chiếu).
- Khi đã đọc văn bản gốc và xác nhận một dòng, đổi `"xac_nhan": null` thành `"xac_nhan": "Họ tên, 05/01/2027"`.
- Thêm luật mới: sao chép một khối luật, đổi `id`, rồi thêm `"so_sanh": "id-do"` vào văn bản tương ứng trong `van-ban.json`.
- Nếu một dòng có ngày hiệu lực khác mốc chung của luật, thêm `"hieu_luc": "2027-07-01"` vào dòng đó.
- Bảng tổng hợp lấy từ `tom_tat` (`cu`, `moi`: mỗi bên một câu ngắn). Màu theo `thay_doi`, chỉ nhận: `Siết chặt` (đỏ), `Nới lỏng` (xanh lá), `Cơ chế mới` (xanh dương), `Giữ hoặc điều chỉnh nhẹ` (xám), `Dự thảo` (tím).

## Bản tiếng Anh và tiếng Hàn

Các nút **Tiếng Việt / English / 한국어** ở đầu trang; hoặc thêm `?lang=en`, `?lang=ko` vào địa chỉ để gửi thẳng bản cần dùng.

- Bản dịch nằm trong `web/data/en.json` và `web/data/ko.json`, mỗi dòng dạng `"câu tiếng Việt": "câu đã dịch"`.
- Khi sửa một câu tiếng Việt, phải thêm câu mới vào cả hai tệp. Nếu chưa thêm, bản dịch hiện câu tiếng Việt và báo có nội dung chưa dịch.
- Tên văn bản do hệ thống tự lấy mỗi ngày cũng hiện bằng tiếng Việt cho đến khi được thêm vào hai tệp này.
