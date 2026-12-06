# Phân tích và thiết kế: đổi tiền Tết Vietcombank

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| **1. Phương án ít tờ nhất** | Chọn `'1'` (`str`); số tiền `text` (`str` số nguyên dương, bội của `10.000`, trong `10.000..3.000.000`) | `Đổi: <k> tờ <mệnh giá>, ...` (giảm dần, bỏ mệnh giá `0` tờ; vd `1.780.000đ` -> `Đổi: 3 tờ 500.000đ, 1 tờ 200.000đ, 1 tờ 50.000đ, 1 tờ 20.000đ, 1 tờ 10.000đ`) và ghi vào lịch sử phiên. | - **Bẫy 3 (số tiền sai: `15000`, `3500000`, `0`, `-10000`, chữ)**: `Lỗi: Số tiền phải là bội của 10.000đ, từ 10.000đ đến 3.000.000đ` (không ghi lịch sử, chương trình không dừng). |
| **2. Số cách đổi** | Chọn `'2'` (`str`); chọn giải pháp `'1'` hoặc `'2'` (`str`); số tiền `text` (`str` hợp lệ) | `Có <k> cách đổi <tiền>.` (vd `Có 451 cách đổi 500.000đ.`, `Có 393119 cách đổi 3.000.000đ.`). | - **Bẫy 1 (cơ sở)**: `10.000đ` -> `1` cách; `20.000đ` -> `2` cách.<br>- **Bẫy 2 (không trùng hoán vị)**: `30.000đ` -> `2` cách (`20k+10k` và `10k+20k` chỉ tính 1 cách).<br>- **Bẫy 3 (số tiền sai)**: `Lỗi: Số tiền phải là bội của 10.000đ, từ 10.000đ đến 3.000.000đ`<br>- **Bẫy 4 (`3.000.000đ`)**: Giải pháp 2 ra `393119` dưới 1 giây, không `RecursionError`.<br>- **Bẫy 5 (menu phụ sai)**: `Lựa chọn không hợp lệ.` và quay lại menu chính. |
| **3. Lịch sử đổi trong phiên** | Chọn `'3'` (`str`) | Danh sách các lượt đổi thành công ở chức năng 1: `Đã đổi: <tiền> (<chi tiết tờ>)`. | Khi chưa có lượt đổi nào: `Chưa có lượt đổi nào.` |
| **4. Đo so sánh hai giải pháp** | Chọn `'4'` (`str`) | Bảng thời gian (`ms`) cho `500.000đ`, `1.000.000đ`, `1.500.000đ` giữa Giải pháp 1 và Giải pháp 2. | Xóa cache trước khi đo (nếu có) để đo đúng chi phí tính toán. |
| **5. Thoát** | Chọn `'5'` (`str`) | `Chúc mừng năm mới! Hẹn gặp lại.` và thoát chương trình. | — |
| **Menu chính sai** | Chuỗi khác `'1'..'5'` (vd `'x'`, `''`) | — | **Bẫy 5**: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` |

## 2. Luồng chương trình

1. Khởi tạo danh sách `history = []`.
2. Lặp vô hạn (`while True`):
   - In menu chính (`show_menu()`), đọc `choice = input("Chọn chức năng (1-5): ").strip()`.
   - Nếu `choice == "1"`: đọc chuỗi tiền, gọi `parse_amount(...)` trong `try/except ValueError`. Nếu hợp lệ, gọi `notes = fewest_notes(amount)` (đệ quy theo chỉ số mệnh giá `DENOMS[i]`), thêm `(amount, notes)` vào `history`, in `Đổi: ...`. Nếu sai, in `Lỗi: <thông báo>`.
   - Nếu `choice == "2"`: in menu phụ `1. Giải pháp 1  2. Giải pháp 2`, đọc `method`. Nếu `method` khác `"1"` và `"2"`, in `Lựa chọn không hợp lệ.` rồi quay lại đầu vòng lặp. Nếu hợp lệ, đọc và kiểm tra số tiền qua `parse_amount(...)`, gọi `count_ways_v1(amount)` hoặc `count_ways_v2(amount)`, in `Có <ways> cách đổi <tiền>.`.
   - Nếu `choice == "3"`: nếu `history` rỗng in `Chưa có lượt đổi nào.`, ngược lại duyệt `history` in từng lượt `Đã đổi: ...`.
   - Nếu `choice == "4"`: gọi `benchmark((500000, 1000000, 1500000))` và in bảng so sánh `ms`.
   - Nếu `choice == "5"`: in `Chúc mừng năm mới! Hẹn gặp lại.` và `break`.
   - Ngược lại: in `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.`.

## 3. Hai giải pháp đếm số cách đổi

### Giải pháp 1 (cây lời gọi với 50.000đ)

- **Ý tưởng:** Duyệt các mệnh giá theo thứ tự cố định `DENOMS = [500000, 200000, 100000, 50000, 20000, 10000]`. Tại trạng thái `(amount, i)`, ta chỉ có hai nhánh:
  1. Dùng thêm 1 tờ mệnh giá `DENOMS[i]`: giữ nguyên chỉ số `i`, giảm tiền thành `amount - DENOMS[i]`.
  2. Bỏ hẳn mệnh giá `DENOMS[i]`: giữ nguyên tiền `amount`, tăng chỉ số lên `i + 1`.
  Vì chỉ đi theo chiều tăng của `i` (không bao giờ quay lại mệnh giá trước), các hoán vị thứ tự tờ (`20k + 10k` và `10k + 20k`) không bị đếm lặp (xử lý Bẫy 2).
- **Mã giả:**
  ```text
  hàm count_ways_v1(amount, i = 0):
      nếu amount == 0: trả về 1
      nếu amount < 0 hoặc i >= len(DENOMS): trả về 0
      trả về count_ways_v1(amount - DENOMS[i], i) + count_ways_v1(amount, i + 1)
  ```
- **Cây lời gọi với `50.000đ`** (ký hiệu `(số tiền, i)` với `DENOMS[3]=50k, DENOMS[4]=20k, DENOMS[5]=10k`):
  ```text
  (50k, 0) ─┬─ (-450k, 0) => 0
            └─ (50k, 1) ─┬─ (-150k, 1) => 0
                         └─ (50k, 2) ─┬─ (-50k, 2) => 0
                                      └─ (50k, 3)
                                           ├─ dùng 50k: (0, 3) => 1                [Cách 1: 50k]
                                           └─ bỏ 50k: (50k, 4)
                                                ├─ dùng 20k: (30k, 4)
                                                │    ├─ dùng 20k: (10k, 4)
                                                │    │    ├─ (-10k, 4) => 0
                                                │    │    └─ (10k, 5) ─┬─ (0, 5) => 1  [Cách 2: 20k+20k+10k]
                                                │    │                 └─ (10k, 6) => 0
                                                │    └─ bỏ 20k: (30k, 5)*
                                                │         ├─ (20k, 5)* -> (10k, 5)* -> 1 [Cách 3: 20k+3×10k]
                                                │         └─ (30k, 6) => 0
                                                └─ bỏ 20k: (50k, 5)
                                                     ├─ (40k, 5) -> (30k, 5)* -> (20k, 5)* -> (10k, 5)* -> 1 [Cách 4: 5×10k]
                                                     └─ (50k, 6) => 0
  ```
- **Vì sao Giải pháp 1 chậm:** Các bài toán con có cùng cặp `(amount, i)` bị tính đi tính lại rất nhiều lần (ví dụ ngay ở `50.000đ` đã thấy `(30k, 5)*`, `(20k, 5)*`, `(10k, 5)*` lặp lại). Khi số tiền tăng lên `1.500.000đ` hoặc `3.000.000đ`, số nhánh tăng theo hàm mũ so với số tờ tối đa, dẫn đến hàng triệu lời gọi trùng lặp.

### Giải pháp 2

- **Ý tưởng (Quy hoạch động Bottom-Up 1 chiều theo đơn vị `10.000đ`):**
  Thay vì đệ quy từ trên xuống, dùng mảng `dp` kích thước `target + 1` (với `target = amount // 10000`), trong đó `dp[s]` là số cách đổi số tiền `s * 10.000đ`. Khởi tạo `dp[0] = 1`. Duyệt lần lượt từng mệnh giá `denom` trong `DENOMS[i:]` ở vòng ngoài (để giữ cố định thứ tự mệnh giá, không đếm trùng hoán vị) và cập nhật `dp[s] += dp[s - step]` với `s` từ `step` đến `target` (`step = denom // 10000`).
- **Mã giả:**
  ```text
  hàm count_ways_v2(amount, i = 0):
      nếu amount < 0: trả về 0
      nếu amount == 0: trả về 1
      unit = 10000 nếu amount % 10000 == 0 ngược lại 1
      target = amount // unit
      dp = mảng gồm (target + 1) số 0; dp[0] = 1
      với mỗi denom trong DENOMS[i:]:
          step = denom // unit
          với s từ step đến target:
              dp[s] = dp[s] + dp[s - step]
      trả về dp[target]
  ```

## 4. So sánh

| Tiêu chí | Giải pháp 1 (`count_ways_v1`) | Giải pháp 2 (`count_ways_v2`) |
|---|---|---|
| **Tốc độ (số đo)** | Rất chậm khi số tiền lớn (tăng theo hàm mũ: `102.36 ms` ở `1.500.000đ`, mất nhiều giây ở `3.000.000đ`). | Cực nhanh, tuyến tính `O(k * target)` (`0.035 ms` ở `1.500.000đ`, dưới `1 ms` với `3.000.000đ`). |
| **Bộ nhớ phụ** | `O(amount / 10.000)` trên call stack (tối đa khoảng `306` khung ở `3.000.000đ`). | `O(amount / 10.000)` cho mảng `dp` 1D (`301` phần tử ở `3.000.000đ`). |
| **Độ sâu đệ quy** | Tới `amount // 10000 + len(DENOMS)` (`~306` ở `3.000.000đ`; nếu số tiền lớn hơn `10.000.000đ` sẽ gặp `RecursionError`). | `0` (dùng vòng lặp hoàn toàn, không bao giờ gặp `RecursionError`). |
| **Độ dễ đọc** | Ngắn gọn, trực quan theo định nghĩa chia để trị. | Dễ đọc với cấu trúc 2 vòng lặp lồng nhau quen thuộc của quy hoạch động 1D. |
| **Phù hợp quầy đổi tiền** | Không phù hợp: khách đổi `2–3 triệu` phải chờ lâu, nghẽn quầy giao dịch giờ cao điểm Tết. | Rất phù hợp: phản hồi tức thì (< 1 ms), ổn định, mở rộng được cho số tiền lớn hơn mà không lo tràn stack. |

**Phiên bản Python, máy đo:** Python `3.14.10`, Linux x86_64 (`AMD Ryzen 5 7520U with Radeon Graphics`).

| Số tiền | Giải pháp 1 (ms) | Giải pháp 2 (ms) |
|---|---|---|
| 500.000đ | 0.96 | 0.019 |
| 1.000.000đ | 16.11 | 0.028 |
| 1.500.000đ | 102.36 | 0.035 |

**Lựa chọn và lý do:** Chọn **Giải pháp 2 (Quy hoạch động Bottom-Up)** làm giải pháp chính cho quầy Vietcombank vì cho cùng kết quả chính xác (`393.119` cách với `3.000.000đ`), nhanh hơn hàng nghìn lần ở mệnh giá lớn (`102.36 ms` giảm xuống `0.035 ms` ở `1.500.000đ`), độ sâu đệ quy bằng `0` (không bao giờ gặp `RecursionError` và không cần tăng giới hạn đệ quy), đáp ứng tốt nhu cầu phục vụ nhanh tại quầy dịp Tết.
