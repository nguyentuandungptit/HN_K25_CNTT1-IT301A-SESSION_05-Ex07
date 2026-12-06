"""Chương trình menu dòng lệnh quầy đổi tiền Tết Vietcombank. Chạy: python main.py"""
from doi_tien import money, parse_amount, count_ways_v1, count_ways_v2, fewest_notes, benchmark

AMOUNTS = (500000, 1000000, 1500000)


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== VIETCOMBANK HOÀN KIẾM - ĐỔI TIỀN MỚI =====")
    print("1. Phương án ít tờ nhất")
    print("2. Số cách đổi")
    print("3. Lịch sử đổi trong phiên")
    print("4. Đo so sánh hai giải pháp")
    print("5. Thoát")


def format_notes(notes):
    """Ghép danh sách (mệnh giá, số tờ) thành chuỗi hiển thị."""
    return ", ".join(f"{count} tờ {money(denom)}" for denom, count in notes)


def main():
    """Vòng lặp menu: đọc lựa chọn 1-5; lỗi dữ liệu in "Lỗi: <thông báo>"."""
    history = []
    while True:
        show_menu()
        choice = input("Chọn chức năng (1-5): ").strip()
        if choice == "1":
            try:
                amount = parse_amount(input("Số tiền đổi (đồng): "))
                notes = fewest_notes(amount)
                history.append((amount, notes))
                print(f"Đổi: {format_notes(notes)}")
            except ValueError as err:
                print(f"Lỗi: {err}")
        elif choice == "2":
            print("1. Giải pháp 1  2. Giải pháp 2")
            method = input("Chọn giải pháp: ").strip()
            if method not in ("1", "2"):
                print("Lựa chọn không hợp lệ.")
                continue
            try:
                amount = parse_amount(input("Số tiền đổi (đồng): "))
                ways = count_ways_v1(amount) if method == "1" else count_ways_v2(amount)
                print(f"Có {ways} cách đổi {money(amount)}.")
            except ValueError as err:
                print(f"Lỗi: {err}")
        elif choice == "3":
            if not history:
                print("Chưa có lượt đổi nào.")
            else:
                for amount, notes in history:
                    print(f"Đã đổi: {money(amount)} ({format_notes(notes)})")
        elif choice == "4":
            print("số tiền | giải pháp 1 (ms) | giải pháp 2 (ms)")
            for amount, v1_ms, v2_ms in benchmark(AMOUNTS):
                print(f"{money(amount)} | {v1_ms:.2f} | {v2_ms:.3f}")
        elif choice == "5":
            print("Chúc mừng năm mới! Hẹn gặp lại.")
            break
        else:
            print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")


if __name__ == "__main__":
    main()
