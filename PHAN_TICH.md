# Phân tích và thiết kế: BIDV Statement CLI

## 1. Input / Output

| Chức năng | Input | Output khi hợp lệ | Trường hợp biên / lỗi |
|---|---|---|---|
| 1. Xem sao kê | Không có | In từng giao dịch theo ngày và thứ tự phát sinh | Sổ rỗng: không có dòng giao dịch |
| 2. Thêm giao dịch | Ngày `YYYY-MM-DD`, số tiền nguyên khác 0 trong [-500.000.000, 500.000.000], nội dung 1–30 ký tự | Sinh mã GD tăng dần; chèn sau các giao dịch cùng ngày; in mã và vị trí từ 0 | Ngày sai: `Ngày phải có dạng YYYY-MM-DD`; số tiền sai: `Số tiền phải là số nguyên khác 0, từ -500000000 đến 500000000`; nội dung sai: `Nội dung phải có từ 1 đến 30 ký tự`. Lỗi không thay đổi sổ và không tăng mã |
| 3. Tra khoảng ngày | Ngày bắt đầu, ngày kết thúc | In các giao dịch thuộc khoảng đóng và tổng số giao dịch, tiền vào, tiền ra | Khoảng rỗng hoặc sổ rỗng: 0 giao dịch, hai tổng bằng 0; ngày sai hoặc khoảng ngược: in lỗi, không in giao dịch |
| 4. Đo so sánh | Không có; dùng n = 20.000, 40.000, 80.000 và 200 khoảng ngẫu nhiên | Bảng thời gian duyệt toàn sổ và bisect (ms) | Dữ liệu đo được tạo riêng, không làm thay đổi sổ đang xem |
| 5. Thoát | Lựa chọn 5 | In số giao dịch hiện có và kết thúc | Lựa chọn khác 1–5: thông báo lựa chọn không hợp lệ, tiếp tục menu |

**Các bẫy cần xử lý:**
- Khoảng `2026-12-01` đến `2026-12-05` gồm đủ 6 giao dịch: 2 giao dịch ngày đầu và 3 giao dịch ngày cuối.
- Khoảng `2026-12-06` đến `2026-12-07`, hoặc tháng 11, trả danh sách rỗng và tổng tiền vào/ra bằng 0.
- Khoảng ngược báo `Khoảng ngày không hợp lệ: <từ> - <đến>`; ngày không đúng định dạng báo lỗi ngày.
- Thêm vào ngày đã có phải đứng sau mọi giao dịch ngày đó; thêm ngày cũ chèn đúng vị trí. Mọi lỗi thêm đều không tăng mã.
- `bounds` chỉ thực hiện hai phép tìm nhị phân, không duyệt sổ.

## 2. Luồng chương trình

1. Khởi tạo `Statement(make_rows())`; tạo `rows`, `dates` song song và mã tiếp theo.
2. In menu trong vòng lặp, đọc lựa chọn.
3. Xem sao kê: in `rows`.
4. Thêm: đọc ngày, số tiền, nội dung; gọi `Statement.add`. Bắt `ValueError` và in `Lỗi: ...`, sau đó quay lại menu.
5. Tra khoảng: gọi `period`, in kết quả; gọi `summary` để in số giao dịch và hai tổng. Nếu dữ liệu sai, chỉ in lỗi.
6. Đo: gọi `benchmark`, in tiêu đề và ba dòng số liệu.
7. Thoát: in số giao dịch hiện có và kết thúc.

## 3. Chọn bisect_left / bisect_right; bảng hai mốc

`dates` tăng dần theo ngày. Với khoảng đóng `[start, end]`:
- Mốc trái `i = bisect_left(dates, start)`: vị trí đầu tiên có ngày **lớn hơn hoặc bằng** ngày bắt đầu.
- Mốc phải `j = bisect_right(dates, end)`: vị trí đầu tiên có ngày **lớn hơn** ngày kết thúc.
- Kết quả là `rows[i:j]`, nên lấy đủ mọi giao dịch ở cả hai ngày biên.

Với dữ liệu mẫu, các mốc (chỉ số bắt đầu từ 0):

| Khoảng ngày | Mốc trái `i` | Mốc phải `j` | Số giao dịch |
|---|---:|---:|---:|
| 2026-12-01 đến 2026-12-05 | 0 | 6 | 6 |
| 2026-12-06 đến 2026-12-07 | 6 | 6 | 0 |
| 2026-11-01 đến 2026-11-30 | 0 | 0 | 0 |

Ngày đầu dùng `bisect_left` để không bỏ giao dịch trùng ngày bắt đầu. Ngày cuối dùng `bisect_right` để lấy qua toàn bộ phần tử trùng ngày kết thúc.

Khi thêm giao dịch ngày `d`, dùng `bisect_right(dates, d)`. Mốc này nằm sau tất cả ngày bằng `d`, bảo toàn thứ tự phát sinh trong cùng ngày.

## 4. List dates song song

Không bisect trực tiếp trên `rows` vì mỗi phần tử là tuple `(ngày, mã, số tiền, nội dung)`. Tìm kiếm tuple sẽ so sánh tiếp mã và các trường sau khi ngày bằng nhau; điều đó không biểu diễn chính xác mốc đầu/cuối của toàn bộ một ngày. List `dates` chỉ chứa khóa ngày, nên bisect xác định ranh giới ngày rõ ràng và nhanh.

Đổi lại, mỗi lần thêm phải chèn cả vào `rows` và `dates` tại cùng vị trí để giữ bất biến `dates[i] == rows[i][0]`. Tìm vị trí mất O(log n), nhưng thao tác chèn list phải dịch phần tử nên tốn O(n) thời gian; bộ nhớ phụ O(n).

## 5. Số đo và Big-O

Đo bằng `timeit`, cùng 200 khoảng ngày ngẫu nhiên cho mỗi kích thước. Kết quả trên môi trường thực thi bài này:

- Python: **3.13.5**
- Bảng đo:

| n | Duyệt cả sổ (ms) | Bisect + lát cắt (ms) |
|---:|---:|---:|
| 20.000 | 785.40 | 20.78 |
| 40.000 | 1,424.47 | 33.58 |
| 80.000 | 2,430.84 | 62.00 |

Kết quả thời gian có thể khác tùy máy, phiên bản Python và tải hệ thống. Khi n tăng gấp đôi, cách duyệt toàn sổ có xu hướng tăng gần tuyến tính theo n; bisect tìm hai mốc trong O(log n), sau đó lát cắt tốn O(k) để sao chép k giao dịch được trả về. Vì vậy `bounds` là O(log n), còn `period` là O(log n + k). Nếu khoảng trả về rất rộng thì chi phí tạo list kết quả vẫn phụ thuộc k.

`period_scan` duyệt toàn bộ n giao dịch nên O(n) cho mỗi truy vấn. `bounds` dùng hai phép bisect trên `dates`, O(log n), không tính chi phí tạo kết quả. Thêm giao dịch gồm tìm vị trí O(log n) nhưng chèn vào hai list O(n).
