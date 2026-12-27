"""Sao kê BIDV: tra khoảng ngày bằng bisect trên danh sách dates song song."""
from bisect import bisect_left, bisect_right
from datetime import date
import random
import timeit


def make_rows():
    """Có sẵn. Dữ liệu mẫu đã xếp theo ngày; cùng ngày theo thứ tự phát sinh."""
    return [("2026-12-01", "GD0001", 15000000, "Nhận lương"), ("2026-12-01", "GD0002", -350000, "Thanh toán điện"),
            ("2026-12-03", "GD0003", -1200000, "Chuyển khoản"), ("2026-12-05", "GD0004", -89000, "Mua sắm online"),
            ("2026-12-05", "GD0005", 2000000, "Nhận chuyển khoản"), ("2026-12-05", "GD0006", -45000, "Cà phê"),
            ("2026-12-08", "GD0007", -5000000, "Gửi tiết kiệm"), ("2026-12-10", "GD0008", -150000, "Nạp điện thoại")]


def money(value):
    """Có sẵn. Định dạng số tiền có dấu chấm ngăn cách hàng nghìn."""
    return "{:,}".format(value).replace(",", ".") + "đ"


def check_date(text):
    """Có sẵn. Kiểm tra ngày dạng YYYY-MM-DD và trả chuỗi đã bỏ khoảng trắng."""
    t = text.strip()
    try:
        if len(t) != 10 or date.fromisoformat(t).isoformat() != t:
            raise ValueError
    except (ValueError, TypeError):
        raise ValueError("Ngày phải có dạng YYYY-MM-DD")
    return t


def period_scan(rows, start, end):
    """Có sẵn. Bản cũ: duyệt cả sổ, trả giao dịch trong khoảng đóng."""
    return [r for r in rows if start <= r[0] <= end]


class Statement:
    """Sổ xếp theo ngày; dates[i] luôn bằng rows[i][0]."""

    def __init__(self, rows=()):
        self.rows = list(rows)
        self.dates = [r[0] for r in self.rows]
        self.next_no = len(self.rows) + 1

    def add(self, date_text, amount_text, note):
        """Thêm giao dịch sau các giao dịch cùng ngày; trả (mã, vị trí từ 0)."""
        transaction_date = check_date(date_text)
        try:
            amount_string = amount_text.strip()
            if not amount_string or amount_string in ("+", "-"):
                raise ValueError
            amount = int(amount_string)
            if amount == 0 or not -500000000 <= amount <= 500000000:
                raise ValueError
        except (ValueError, AttributeError):
            raise ValueError("Số tiền phải là số nguyên khác 0, từ -500000000 đến 500000000")
        clean_note = note.strip()
        if not 1 <= len(clean_note) <= 30:
            raise ValueError("Nội dung phải có từ 1 đến 30 ký tự")

        # bisect_right đặt giao dịch mới sau toàn bộ giao dịch cùng ngày.
        position = bisect_right(self.dates, transaction_date)
        code = "GD%04d" % self.next_no
        row = (transaction_date, code, amount, clean_note)
        self.rows.insert(position, row)
        self.dates.insert(position, transaction_date)
        self.next_no += 1
        return code, position

    def bounds(self, start_text, end_text):
        """Trả hai mốc [đầu, sau cuối) bằng bisect; không duyệt danh sách."""
        start = check_date(start_text)
        end = check_date(end_text)
        if start > end:
            raise ValueError("Khoảng ngày không hợp lệ: %s - %s" % (start, end))
        left = bisect_left(self.dates, start)
        right = bisect_right(self.dates, end)
        return left, right

    def period(self, start_text, end_text):
        """Trả list mới gồm các giao dịch trong khoảng ngày đóng."""
        left, right = self.bounds(start_text, end_text)
        return self.rows[left:right]

    def summary(self, start_text, end_text):
        """Trả (số giao dịch, tổng tiền vào, tổng tiền ra)."""
        selected = self.period(start_text, end_text)
        incoming = sum(row[2] for row in selected if row[2] > 0)
        outgoing = sum(row[2] for row in selected if row[2] < 0)
        return len(selected), incoming, outgoing


def fake_rows(rng, count):
    """Có sẵn. Tạo sổ giả xếp theo ngày."""
    days = sorted("2026-%02d-%02d" % (rng.randint(1, 12), rng.randint(1, 28)) for _ in range(count))
    return [(d, "GD%06d" % k, rng.choice((-1, 1)) * rng.randint(1, 500) * 1000, "x") for k, d in enumerate(days)]


def benchmark(sizes=(20000, 40000, 80000), queries=200):
    """Đo tổng thời gian xử lý cùng các khoảng ngẫu nhiên; trả các thời gian mili giây."""
    rng = random.Random(20)
    pairs = []
    for _ in range(queries):
        first = "2026-%02d-%02d" % (rng.randint(1, 12), rng.randint(1, 28))
        second = "2026-%02d-%02d" % (rng.randint(1, 12), rng.randint(1, 28))
        pairs.append((min(first, second), max(first, second)))

    results = []
    for size in sizes:
        rows = fake_rows(random.Random(20 + size), size)
        dates = [row[0] for row in rows]

        def scan_all():
            return [period_scan(rows, start, end) for start, end in pairs]

        def use_bisect():
            return [rows[bisect_left(dates, start):bisect_right(dates, end)]
                    for start, end in pairs]

        scan_ms = timeit.timeit(scan_all, number=1) * 1000
        bisect_ms = timeit.timeit(use_bisect, number=1) * 1000
        results.append((size, scan_ms, bisect_ms))
    return results
