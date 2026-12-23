"""Lịch hẹn khám trong ngày của Vinmec: hai giải pháp cùng giao diện, đổi giải pháp giữa chừng, đo so sánh."""
import random
import timeit


def check_code(code):
    """Có sẵn. Mã hẹn dạng VM và 4 chữ số; trả mã viết hoa."""
    c = code.strip().upper()
    if len(c) != 6 or c[:2] != "VM" or not c[2:].isdigit():
        raise ValueError("Mã hẹn phải có dạng VM và 4 chữ số")
    return c


def check_time(text):
    """Có sẵn. Giờ khám HH:MM từ 07:00 đến 17:00."""
    t = text.strip()
    if not (len(t) == 5 and t[2] == ":" and t[:2].isdigit() and t[3:].isdigit()) or int(t[3:]) > 59 \
            or not "07:00" <= t <= "17:00":
        raise ValueError("Giờ khám phải có dạng HH:MM từ 07:00 đến 17:00")
    return t


class ScheduleV1:
    """Giải pháp 1: thêm vào cuối rồi xếp lại cả lịch. Lỗi: mã sai, mã trùng ("Mã hẹn đã có: <mã>"), giờ sai, lịch trống ("Không còn lịch hẹn")."""

    def __init__(self, items=()):
        self._items = list(items)
        # Tập mã đã dùng (kể cả bệnh nhân đã được gọi) để kiểm tra trùng nhanh.
        self._used_codes = {code for _, code in self._items}

    def _validate(self, code, time_text):
        """Kiểm tra dữ liệu theo thứ tự: mã sai, mã trùng, giờ sai; trả (giờ, mã)."""
        clean_code = check_code(code)
        if clean_code in self._used_codes:
            raise ValueError(f"Mã hẹn đã có: {clean_code}")
        return check_time(time_text), clean_code

    def add(self, code, time_text):
        """Thêm lịch hẹn; trả vị trí (đếm từ 1) của lịch hẹn trong lịch đã xếp."""
        entry = self._validate(code, time_text)
        self._items.append(entry)
        self._used_codes.add(entry[1])
        self._reorder()
        return self._items.index(entry) + 1

    def _reorder(self):
        """Xếp lại cả lịch bằng thuật toán sắp xếp chọn (selection sort)."""
        items = self._items
        for start in range(len(items) - 1):
            smallest = start
            for k in range(start + 1, len(items)):
                if items[k] < items[smallest]:
                    smallest = k
            items[start], items[smallest] = items[smallest], items[start]

    def pop_next(self):
        """Lấy ra lịch hẹn sớm nhất; trả (giờ, mã)."""
        if not self._items:
            raise ValueError("Không còn lịch hẹn")
        return self._items.pop(0)

    def snapshot(self):
        """List (giờ, mã) theo thứ tự khám (bản chép)."""
        return list(self._items)


class ScheduleV2(ScheduleV1):
    """Giải pháp 2: cùng giao diện ScheduleV1, nhưng không được xếp lại cả lịch ở mỗi lần thêm."""

    def add(self, code, time_text):
        """Thêm lịch hẹn; trả vị trí (đếm từ 1) của lịch hẹn trong lịch đã xếp."""
        entry = self._validate(code, time_text)
        # Tìm nhị phân vị trí chèn: phần tử đầu tiên lớn hơn lịch mới.
        low, high = 0, len(self._items)
        while low < high:
            middle = (low + high) // 2
            if entry < self._items[middle]:
                high = middle
            else:
                low = middle + 1
        self._items.insert(low, entry)
        self._used_codes.add(entry[1])
        return low + 1


def switch(schedule, which):
    kinds = {"1": ScheduleV1, "2": ScheduleV2}
    choice = which.strip()
    if choice not in kinds:
        raise ValueError("Giải pháp phải là 1 hoặc 2")
    new_schedule = kinds[choice](schedule.snapshot())
    new_schedule._used_codes = set(schedule._used_codes)
    return new_schedule


def make_schedule(kind=ScheduleV2):
    s = kind()
    for code, time in (("VM1001", "08:30"), ("VM1002", "07:45"), ("VM1003", "10:15"), ("VM1004", "08:30")):
        s.add(code, time)
    return s


def benchmark(sizes=(100, 200, 400)):
    rows = []
    for size in sizes:
        rng = random.Random(7)
        data = []
        for k in range(size):
            minutes = rng.randint(7 * 60, 17 * 60)
            data.append(("VM%04d" % k, "%02d:%02d" % divmod(minutes, 60)))

        times = []
        for kind in (ScheduleV1, ScheduleV2):
            def fill():
                schedule = kind()
                for code, time_text in data:
                    schedule.add(code, time_text)

            times.append(timeit.timeit(fill, number=1) * 1000)
        rows.append((size, times[0], times[1]))
    return rows