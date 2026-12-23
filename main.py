from lich_hen import make_schedule, switch, benchmark


def show_menu():
    print()
    print("===== VINMEC - LỊCH HẸN KHÁM =====")
    print("1. Xem lịch hẹn")
    print("2. Thêm lịch hẹn")
    print("3. Gọi bệnh nhân tiếp theo")
    print("4. Chọn giải pháp")
    print("5. Đo so sánh hai giải pháp")
    print("6. Thoát")


def view_schedule(schedule):
    """Chức năng 1: in lịch theo thứ tự khám."""
    items = schedule.snapshot()
    if not items:
        print("Lịch đang trống")
    for position, (time_text, code) in enumerate(items, start=1):
        print(f"{position}. {time_text} | {code}")


def add_appointment(schedule):
    """Chức năng 2: nhập mã, giờ rồi thêm vào lịch."""
    code = input("Mã hẹn: ")
    time_text = input("Giờ khám (HH:MM): ")
    position = schedule.add(code, time_text)
    print(f"Đã thêm, đứng thứ {position} trong lịch")


def call_next(schedule):
    """Chức năng 3: gọi bệnh nhân có lịch sớm nhất."""
    time_text, code = schedule.pop_next()
    print(f"Mời bệnh nhân {code} (hẹn {time_text})")


def choose_solution(schedule):
    """Chức năng 4: menu phụ; trả lịch của giải pháp được chọn."""
    print("1. Giải pháp 1 (thêm cuối rồi xếp lại cả lịch)")
    print("2. Giải pháp 2 (tìm nhị phân rồi chèn)")
    which = input("Chọn giải pháp (1-2): ")
    new_schedule = switch(schedule, which)
    print(f"Đang dùng giải pháp {which.strip()}")
    return new_schedule


def show_benchmark():
    """Chức năng 5: in bảng thời gian đo."""
    print("n | giải pháp 1 (ms) | giải pháp 2 (ms)")
    for size, first_ms, second_ms in benchmark():
        print(f"{size} | {first_ms:.1f} | {second_ms:.1f}")


def main():
    """Vòng lặp menu; bắt đầu với giải pháp 2."""
    schedule = make_schedule()
    while True:
        show_menu()
        try:
            choice = input("Chọn chức năng (1-6): ").strip()
            if choice == "1":
                view_schedule(schedule)
            elif choice == "2":
                add_appointment(schedule)
            elif choice == "3":
                call_next(schedule)
            elif choice == "4":
                schedule = choose_solution(schedule)
            elif choice == "5":
                show_benchmark()
            elif choice == "6":
                break
            else:
                print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6.")
        except ValueError as error:
            print(f"Lỗi: {error}")
        except (EOFError, KeyboardInterrupt):
            print()
            break
    print("Tạm biệt!")


if __name__ == "__main__":
    main()