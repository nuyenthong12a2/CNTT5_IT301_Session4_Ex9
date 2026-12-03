# PHAN_TICH.md — Tra cứu giao dịch theo mã (MoMo)

## 1. Phân tích Input/Output

Quy ước: `codes` là `list[str]`, `target` là `str`, `index` là `int` (mặc định 0), `n = len(codes)`.

| Hàm | Đầu vào | Trả về (trường hợp thường) | Bẫy 1 (thường/thừa dấu cách) | Bẫy 2 (trùng) | Bẫy 3 (list rỗng) | Bẫy 4 (mã trống) | Bẫy 5 (600 dòng) |
|---|---|---|---|---|---|---|---|
| `find_transaction` | `codes: list[str]`, `target: str`, `index: int` | `int`: vị trí (từ 0) của giao dịch khớp đầu tiên; không có → `-1` | `normalize` cả hai phía nên vẫn khớp | Trả về vị trí đầu tiên | `-1`, không lỗi | Không xử lý ở đây (đã chặn ở `search_message`) | Tìm được vị trí 599, không `RecursionError` |
| `count_matches` | như trên | `int`: số giao dịch khớp từ `index` trở đi | Chuẩn hóa nên vẫn đếm đúng | Trả về 2 | `0` | Không xử lý ở đây | Duyệt 600 phần tử, đếm đúng |
| `search_message` | `codes: list[str]`, `target: str` | `str`: `Tìm thấy X ở dòng k.` hoặc `Không tìm thấy giao dịch X.` | Thông báo in mã đã chuẩn hóa | Thêm `(mã xuất hiện m lần, cần kiểm tra trùng)` | `Không tìm thấy giao dịch X.` | `Mã giao dịch trống, vui lòng nhập lại.` | `Tìm thấy ... ở dòng 600.` |

## 2. Ba câu hỏi kiểm tra cho từng hàm đệ quy (Lesson 01)

**`find_transaction`**
- Trường hợp cơ sở: `index >= len(codes)` → `-1`; hoặc `codes[index]` khớp `target` → `index`.
- Phần ghép: không cần tính thêm, kết quả của `find_transaction(codes, target, index + 1)` được trả thẳng lên.
- Tiến về cơ sở: mỗi lần gọi `index` tăng 1, nên sau tối đa `n - index` lần sẽ chạm `index >= len(codes)`.

**`count_matches`**
- Trường hợp cơ sở: `index >= len(codes)` → `0`.
- Phần ghép: `(1 nếu codes[index] khớp, ngược lại 0) + count_matches(codes, target, index + 1)`.
- Tiến về cơ sở: `index` tăng 1 mỗi lần gọi, hữu hạn bước thì chạm `len(codes)`.

## 3. So sánh hai cách đệ quy trên danh sách

| | Cắt `codes[1:]` | Truyền `index` |
|---|---|---|
| Số phần tử sao chép | `(n-1) + (n-2) + ... + 1 + 0 = n(n-1)/2` → **O(n²)** | **0** (chỉ truyền tham chiếu list và một số nguyên) |
| Với n = 600 | 179.700 phần tử | 0 |
| Vi phạm ràng buộc hạ tầng? | Có (tạo list mới mỗi lời gọi) | Không |

→ Chọn cách truyền `index`.

## 4. Chạy tay `find_transaction(["A", "B", "C"], "C")`

| Lời gọi | index | `codes[index]` | Hành động | Giá trị trả về khi quay lên |
|---|---|---|---|---|
| 1 | 0 | "A" ≠ "C" | gọi tiếp index 1 | nhận 2, trả 2 |
| 2 | 1 | "B" ≠ "C" | gọi tiếp index 2 | nhận 2, trả 2 |
| 3 | 2 | "C" == "C" | cơ sở, trả về | **2** |

Kết quả cuối: `2`.

## 5. Call stack lúc sâu nhất khi tìm mã ở dòng 600

```
<module>                                     (1 frame)
search_message(codes, target)                (1 frame)
find_transaction(..., index=0)
 find_transaction(..., index=1)
  ...
   find_transaction(..., index=599)          <- khớp, đáy stack
```

Sâu nhất khoảng 600 frame `find_transaction` + 2 frame ngoài ≈ **602 frame**, dưới giới hạn mặc định của Python (1000) nên chạy được.

**Khách có 5.000 giao dịch:** stack cần khoảng 5.000 frame, vượt giới hạn mặc định nên Python ném `RecursionError: maximum recursion depth exceeded` (đã chạy thử xác nhận).

**Đề xuất xử lý:**
1. Chuyển sang vòng lặp `for`/`while` cho bản chạy thật. Đây là cách an toàn nhất, bộ nhớ phụ O(1). Đề này bắt buộc đệ quy chỉ để thống nhất với thư viện thống kê.
2. Đệ quy chia đôi theo đoạn `[low, high)`: tìm ở nửa trái trước, không có mới tìm nửa phải. Độ sâu chỉ khoảng `log2(n)` (≈ 13 với 5.000), vẫn không cắt list.
3. Tăng `sys.setrecursionlimit(...)` chỉ là giải pháp tạm. Nếu đặt quá cao có thể tràn C stack và làm chương trình crash.

## 6. Bộ dữ liệu thử

`codes_a = ["MM2401", " mm2402", "MM2403 ", "MM2402", "MM2405"]`

| # | Đầu vào | Bẫy | Kết quả mong đợi (tính tay) | Kết quả chạy thật |
|---|---|---|---|---|
| 1 | `codes_a`, `"MM2403"` | thường | `Tìm thấy MM2403 ở dòng 3.` | Đúng như mong đợi |
| 2 | `codes_a`, `"mm2405 "` | 1 | `Tìm thấy MM2405 ở dòng 5.` | Đúng như mong đợi |
| 3 | `codes_a`, `"MM2402"` | 2 | `Tìm thấy MM2402 ở dòng 2 (mã xuất hiện 2 lần, cần kiểm tra trùng).` | Đúng như mong đợi |
| 4 | `[]`, `"MM2401"` | 3 | `find` = -1, `count` = 0, thông báo `Không tìm thấy giao dịch MM2401.` | `find` = -1, `count` = 0, thông báo đúng |
| 5 | `codes_a`, `"   "` | 4 | `Mã giao dịch trống, vui lòng nhập lại.` | Đúng như mong đợi |
| 6 | 600 mã `MM0..MM599`, `"mm599 "` | 5 | `Tìm thấy MM599 ở dòng 600.` | Đúng như mong đợi, không `RecursionError` |
| 7 | `codes_a`, `"MM9999"` | không có | `Không tìm thấy giao dịch MM9999.` | Đúng như mong đợi |
| 8 | `codes_a`, `""` (chuỗi rỗng) | 4 | `Mã giao dịch trống, vui lòng nhập lại.` | Đúng như mong đợi |

## 7. Độ phức tạp (n = số giao dịch)

| Hàm | Thời gian | Bộ nhớ phụ (kể cả call stack) |
|---|---|---|
| `find_transaction` | O(n) (xấu nhất: không có hoặc ở cuối) | O(n) do tối đa n frame |
| `count_matches` | Θ(n) (luôn duyệt hết phần còn lại) | O(n) do n frame |
| `search_message` | O(n) | O(n) (hai hàm đệ quy chạy lần lượt, không chồng stack nên lấy max, không cộng) |

**Tổng số lời gọi của `search_message`** (không tính `normalize`), gọi `p` là vị trí khớp đầu tiên (từ 0):
- Tìm thấy: `find` tốn `p + 1` lời gọi, `count` bắt đầu từ `p` tốn `n - p + 1` lời gọi (kể cả lời gọi cơ sở) → tổng **n + 2** lời gọi.
- Không tìm thấy: chỉ có `find`, tốn **n + 1** lời gọi.
- Mã trống: **0** lời gọi.

Việc đếm bắt đầu từ `position` thay vì từ 0 tránh duyệt lại phần đã biết là không khớp.