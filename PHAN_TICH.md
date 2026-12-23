 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem lịch | Không | Mỗi dòng `k. HH:MM \| VMxxxx` | Lịch trống: `Lịch đang trống`. Cùng giờ: mã nhỏ đứng trước |
| 2. Thêm lịch hẹn | Mã hẹn (str), giờ khám (str) | `Đã thêm, đứng thứ <k> trong lịch` | `Lỗi: Mã hẹn phải có dạng VM và 4 chữ số`; `Lỗi: Mã hẹn đã có: <mã>`; `Lỗi: Giờ khám phải có dạng HH:MM từ 07:00 đến 17:00` |
| 3. Gọi bệnh nhân | Không | `Mời bệnh nhân <mã> (hẹn <giờ>)` | `Lỗi: Không còn lịch hẹn` |
| 4. Chọn giải pháp | `1` hoặc `2` (str) | `Đang dùng giải pháp <k>` | `Lỗi: Giải pháp phải là 1 hoặc 2` |
| 5. Đo so sánh | Không (n = 100, 200, 400) | Bảng `n \| giải pháp 1 (ms) \| giải pháp 2 (ms)` | Đo trên lịch riêng, không đổi lịch đang dùng |
| 6. Thoát | Không | `Tạm biệt!` | Ngắt nhập (Ctrl+C, hết dữ liệu) cũng thoát êm |
| Menu chính | Lựa chọn (str) | Chạy chức năng 1-6 | `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6.` |

Cách xử lý các bẫy:

- **Cùng giờ:** lưu mỗi lịch là cặp `(giờ, mã)`. Python so sánh giờ trước, giờ bằng nhau thì so mã.
- **Hai giải pháp cùng kết quả:** dùng chung hàm kiểm tra dữ liệu `_validate`, thứ tự kiểm tra là mã sai, mã trùng, giờ sai.
- **Đổi giải pháp:** chép cả lịch và tập mã đã dùng.
- **Mã của bệnh nhân đã gọi:** vẫn tính là đã dùng, không thêm lại được (cách hiểu câu "mã đã dùng giữ nguyên").
- **Dữ liệu lớn:** kiểm tra trùng mã bằng `set`, tìm vị trí bằng tìm nhị phân.

 2. Luồng chương trình

```
schedule = make_schedule()          # mặc định giải pháp 2
lặp:
    in menu, đọc lựa chọn
    thử:
        1: in schedule.snapshot()
        2: đọc mã, giờ; k = schedule.add(mã, giờ); in vị trí k
        3: (giờ, mã) = schedule.pop_next(); in lời mời
        4: đọc số giải pháp; schedule = switch(schedule, số)
        5: in bảng benchmark()
        6: thoát vòng lặp
        khác: báo lựa chọn không hợp lệ
    nếu ValueError: in "Lỗi: <thông báo>"
in "Tạm biệt!"
```

 3. Hai giải pháp: ý tưởng, hình, mã giả

Lịch mẫu:

```
[07:45 VM1002] [08:30 VM1001] [08:30 VM1004] [10:15 VM1003]
```

 Giải pháp 1: thêm vào cuối rồi xếp lại cả lịch

```
Sau khi thêm vào cuối:
[07:45 VM1002] [08:30 VM1001] [08:30 VM1004] [10:15 VM1003] [07:00 VM1005]

Sau khi sắp xếp chọn:
[07:00 VM1005] [07:45 VM1002] [08:30 VM1001] [08:30 VM1004] [10:15 VM1003]
```

```
add(mã, giờ):
    kiểm tra dữ liệu
    thêm (giờ, mã) vào cuối
    với i từ 0 đến độ dài - 2:
        tìm phần tử nhỏ nhất trong đoạn từ i đến cuối
        đổi chỗ nó với phần tử i
    trả vị trí của (giờ, mã) + 1
```

 Giải pháp 2: tìm nhị phân rồi chèn đúng chỗ

```
Tìm vị trí cho (07:00, VM1005), đoạn đang xét là [low, high):
low=0, high=4: so với phần tử 2 (08:30 VM1004): nhỏ hơn, high=2
low=0, high=2: so với phần tử 1 (08:30 VM1001): nhỏ hơn, high=1
low=0, high=1: so với phần tử 0 (07:45 VM1002): nhỏ hơn, high=0
Chèn vào vị trí 0:
[07:00 VM1005] [07:45 VM1002] [08:30 VM1001] [08:30 VM1004] [10:15 VM1003]
```

```
add(mã, giờ):
    kiểm tra dữ liệu
    low = 0, high = độ dài
    khi low < high:
        middle = (low + high) // 2
        nếu (giờ, mã) < lịch[middle]: high = middle
        ngược lại: low = middle + 1
    chèn (giờ, mã) vào vị trí low
    trả low + 1
```

 4. Số phép so sánh mỗi lần thêm

Gọi n là số lịch đang có trước khi thêm.

| n | Giải pháp 1: n(n+1)/2 | Giải pháp 2: nhiều nhất ⌊log₂n⌋ + 1 |
|---|---|---|
| 4 | 10 | 3 |
| 100 | 5.050 | 7 |
| 400 | 80.200 | 9 |

- **Giải pháp 1:** sắp xếp chọn trên n+1 phần tử luôn so sánh n + (n-1) + ... + 1 lần, tức O(n²). Thêm lần lượt n lịch là O(n³).
- **Giải pháp 2:** mỗi phép so sánh loại được một nửa đoạn tìm, tức O(log n). `list.insert` vẫn phải dời tối đa n phần tử, nên cả lần thêm là O(n). Việc dời do CPython làm bằng mã C nên rất nhanh. Khi n = 0 không cần so sánh.

 5. So sánh 5 tiêu chí và số đo

| Tiêu chí | Giải pháp 1 | Giải pháp 2 |
|---|---|---|
| Tốc độ mỗi lần thêm | O(n²), chậm rõ khi lịch dài | O(log n) so sánh, O(n) dời phần tử |
| Bộ nhớ | O(n), xếp tại chỗ | O(n), chèn tại chỗ |
| Độ dễ đọc | Rất dễ: thêm rồi xếp | Cần hiểu tìm nhị phân |
| Dễ bảo trì | Ít lỗi biên, nhưng phải viết hàm xếp vì không dùng `sort()` | Cần cẩn thận biên `low`, `high` |
| Phù hợp bối cảnh (hàng nghìn lượt/ngày) | Không phù hợp | Phù hợp |

Số đo chức năng 5:

| n | Giải pháp 1 (ms) | Giải pháp 2 (ms) |
|---|---|---|
| 100 | 5,7 | 0,1 |
| 200 | 42,3 | 0,2 |
| 400 | 351,4 | 0,5 |


 6. Lựa chọn

Chọn giải pháp 2. Lịch hẹn đến liên tục và có thể tới hàng nghìn lượt, nên tốc độ thêm là tiêu chí quan trọng nhất. Giải pháp 2 nhanh hơn nhiều, dùng bộ nhớ tương đương, và phần code phức tạp thêm chỉ gồm một vòng tìm nhị phân ngắn. Giải pháp 1 chỉ hợp khi lịch rất ngắn, hoặc dùng làm bản đối chiếu để kiểm tra giải pháp 2.