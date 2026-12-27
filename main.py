"""Chương trình menu dòng lệnh sao kê BIDV."""
from sao_ke import Statement, make_rows, money, benchmark


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== BIDV - SAO KÊ TÀI KHOẢN =====")
    print("1. Xem sao kê")
    print("2. Thêm giao dịch")
    print("3. Tra giao dịch theo khoảng ngày")
    print("4. Đo so sánh hai cách tra")
    print("5. Thoát")


def show_rows(rows):
    """Có sẵn. In từng giao dịch."""
    for date, code, amount, note in rows:
        print("%s | %s | %s | %s" % (date, code, money(amount), note))


def main():
    """Vòng lặp menu; lỗi dữ liệu không làm dừng chương trình."""
    statement = Statement(make_rows())
    while True:
        show_menu()
        choice = input("Chọn chức năng (1-5): ").strip()
        if choice == "1":
            show_rows(statement.rows)
        elif choice == "2":
            try:
                transaction_date = input("Ngày (YYYY-MM-DD): ")
                amount = input("Số tiền (âm là tiền ra): ")
                note = input("Nội dung: ")
                code, position = statement.add(transaction_date, amount, note)
                print("Đã thêm %s ở vị trí %d" % (code, position))
            except ValueError as error:
                print("Lỗi: " + str(error))
        elif choice == "3":
            try:
                start = input("Từ ngày (YYYY-MM-DD): ")
                end = input("Đến ngày (YYYY-MM-DD): ")
                rows = statement.period(start, end)
                show_rows(rows)
                count, incoming, outgoing = statement.summary(start, end)
                print("Có %d giao dịch | tiền vào %s | tiền ra %s" %
                      (count, money(incoming), money(outgoing)))
            except ValueError as error:
                print("Lỗi: " + str(error))
        elif choice == "4":
            print("n | duyệt cả sổ (ms) | bisect (ms)")
            for size, scan_ms, bisect_ms in benchmark():
                print("%d | %.2f | %.2f" % (size, scan_ms, bisect_ms))
        elif choice == "5":
            print("Sổ có %d giao dịch. Tạm biệt!" % len(statement.rows))
            break
        else:
            print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")


if __name__ == "__main__":
    main()
