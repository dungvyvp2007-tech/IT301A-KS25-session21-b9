# Gợi ý combo hai dịch vụ dùng hết voucher

## 1. Đầu vào và đầu ra

Giá và mệnh giá voucher tính theo nghìn đồng. Chỉ số bắt đầu từ 0. Mỗi dòng dịch vụ là một cặp (tên, giá). Mọi hàm giữ nguyên thứ tự hiển thị.

| Hàm | Đầu vào | Kết quả hợp lệ | Trường hợp đặc biệt |
|---|---|---|---|
| `clean_prices` | services: list[tuple[str, int]] | list[int] theo thứ tự gốc | Giữ cả giá 0 và âm để chỉ số không bị lệch. Danh sách rỗng trả []. |
| `find_combo_brute` | prices: list[int], voucher: int | Cặp (i, j) đầu tiên theo thứ tự duyệt i rồi j, i < j | Chỉ xét hai giá dương. Trả None khi không có cặp, kể cả khi có dưới hai dịch vụ. |
| `find_combo_hash` | prices: list[int], voucher: int | Cặp (i, j) có j nhỏ nhất, ưu tiên i đầu tiên nếu trùng giá | Hai giá bằng nhau được ghép khi nằm ở hai vị trí khác nhau. Không tìm thấy thì trả None. |
| `suggest` | services: list[tuple[str, int]], voucher: int | Chuỗi như `Voucher 730: Spa + Tour nửa ngày (480 + 250)` | Nếu không ghép được hoặc danh sách rỗng, trả chuỗi như `Voucher 960: chưa có combo phù hợp`. |
| `suggest_all` | services như trên, vouchers: list[int] | list[str] theo thứ tự voucher, cuối cùng là số voucher ghép được trên tổng số | Mệnh giá lặp vẫn tính từng voucher. Không có voucher trả `["Có combo: 0/0 voucher"]`. |

## 2. Quy trình tối ưu bốn bước

1. **Vét cạn.** Duyệt i từ đầu, sau đó duyệt j từ i + 1. Trả ngay khi hai giá đều dương và có tổng đúng bằng voucher.
2. **Xác định phần việc lặp.** Khi xét một giá, ta chỉ cần biết giá bù có xuất hiện ở vị trí khác hay không. Vét cạn lại so từng cặp, nên một giá có thể được đọc nhiều lần.
3. **Chọn bảng băm.** Lưu vị trí đầu tiên của từng giá dương đã gặp để tra giá bù trung bình O(1). Hai con trỏ từ hai đầu cần dãy giá có thứ tự để loại ứng viên. Dữ liệu hiện theo thứ tự quảng bá, còn xếp một bản sao kèm chỉ số sẽ tốn O(n log n) và có thể làm thay đổi cặp được ưu tiên.
4. **Đối chiếu.** Trên 400 bộ ngẫu nhiên nhỏ, kiểm tra hai cách cùng tìm được cặp hoặc cùng trả None. Khi có cặp, kiểm tra 0 ≤ i < j < n, hai giá dương và tổng đúng. Hai cặp khác nhau vẫn có thể hợp lệ.

## 3. Giải thuật find_combo_hash và lưu đồ

1. **B1.** Khởi tạo từ điển rỗng `seen`, ánh xạ giá sang chỉ số đầu tiên.
2. **B2.** Đọc vị trí j và giá hiện tại. Nếu giá không dương thì bỏ qua.
3. **B3.** Tính `need = voucher - price`. Nếu need có trong seen, trả (seen[need], j).
4. **B4.** Nếu chưa tìm được cặp, dùng `setdefault` ghi giá hiện tại khi giá đó chưa có trong từ điển. Tiếp tục B2.
5. **B5.** Duyệt hết mà chưa khớp thì trả None.

Trước mỗi lượt, seen chỉ chứa giá dương tại các vị trí nhỏ hơn j. Tra trước khi ghi bảo đảm không bao giờ dùng một dịch vụ hai lần.

```mermaid
flowchart TD
    A[Tạo seen rỗng] --> B{Còn dịch vụ?}
    B -- Không --> C[Trả None]
    B -- Có --> D[Đọc j và giá]
    D --> E{Giá dương?}
    E -- Không --> B
    E -- Có --> F[Tính giá bù]
    F --> G{Giá bù có trong seen?}
    G -- Có --> H[Trả vị trí đã lưu và j]
    G -- Không --> I[Ghi giá nếu chưa có]
    I --> B
```

## 4. Chạy tay hai voucher

Dãy giá mẫu P = [150, 320, 480, 0, 250, 600, 410, 250]. Mỗi voucher bắt đầu với seen rỗng. Cột cuối ghi trạng thái sau khi xử lý, trước khi sang dòng tiếp theo.

| j | Giá | Cần cho 730 | Cần cho 500 | seen sau lượt |
|---:|---:|---|---|---|
| 0 | 150 | 580 | 350 | {150: 0} |
| 1 | 320 | 410 | 180 | {150: 0, 320: 1} |
| 2 | 480 | 250 | 20 | {150: 0, 320: 1, 480: 2} |
| 3 | 0 | Bỏ qua | Bỏ qua | {150: 0, 320: 1, 480: 2} |
| 4 | 250 | 480, trả (2, 4) | 250, chưa thấy | Với 730 giữ nguyên như lượt 3. Với 500 có {150: 0, 320: 1, 480: 2, 250: 4} |
| 5 | 600 | Đã dừng | −100 | {150: 0, 320: 1, 480: 2, 250: 4, 600: 5} |
| 6 | 410 | Đã dừng | 90 | {150: 0, 320: 1, 480: 2, 250: 4, 600: 5, 410: 6} |
| 7 | 250 | Đã dừng | 250, trả (4, 7) | {150: 0, 320: 1, 480: 2, 250: 4, 600: 5, 410: 6} |

Với 730, vét cạn ưu tiên i = 1 nên tìm Bữa tối và Massage chân (320 + 410). Bảng băm gặp j = 4 trước j = 6 nên chọn Spa và Tour nửa ngày (480 + 250). Với 500, hai tour cùng giá 250 ở hai vị trí khác nhau.

## 5. Bộ dữ liệu thử

| Giá và voucher | Mong đợi | Vét cạn thực tế | Bảng băm thực tế |
|---|---|---|---|
| [], 500 | None | None | None |
| [480], 960 | None | None | None |
| [250, 250], 500 | (0, 1) | (0, 1) | (0, 1) |
| [150, 0], 150 | None | None | None |
| [−50, 300, 250], 250 | None | None | None |
| [120, 120, 180], 300 | (0, 2) | (0, 2) | (0, 2) |
| P, 730 | (1, 6) hoặc (2, 4) | (1, 6) | (2, 4) |
| P, 500 | (4, 7) | (4, 7) | (4, 7) |
| Giá từ 1 đến 100.000, voucher 3 | (0, 1) | (0, 1) | (0, 1) |

Kiểm tra riêng `suggest_all` với 100.000 dịch vụ, 29 voucher trị giá 10⁹ và một voucher 199.999. Chỉ hai dịch vụ cuối ghép được 99.999 + 100.000. Kết quả thực tế là `Có combo: 1/30 voucher` và đạt giới hạn 2 giây.

## 6. Độ phức tạp

- Vét cạn tốn O(n²) thời gian trong trường hợp xấu nhất và O(1) bộ nhớ phụ. Với 100.000 giá dương và không có cặp, số cặp phải xét là 100.000 × 99.999 / 2 = 4.999.950.000.
- Bảng băm duyệt một lượt, tốn O(n) thời gian trung bình và O(n) bộ nhớ phụ. Khi có nhiều va chạm băm, thời gian xấu nhất có thể tới O(n²).
- Với q voucher có d mệnh giá khác nhau, `suggest_all` lấy danh sách giá một lần rồi lưu kết quả cho từng mệnh giá trong lần gọi đó. Thời gian trung bình O(n + dn + q), bộ nhớ phụ O(n + d) ngoài danh sách kết quả.
