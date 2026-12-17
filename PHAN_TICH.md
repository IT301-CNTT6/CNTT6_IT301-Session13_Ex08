
# Phân tích lỗi: bộ nhớ đệm báo giá

## 1. Chạy tay kịch bản (mã hiện tại)

| Lần hỏi | Khóa | Gọi dịch vụ? | _cache sau lần hỏi |
|---|---|---|---|
| Bike 5.2 km | 5 | Có | {5: 35400} |
| Car 5.2 km | 5 | Không | {5: 35400} |
| Bike 5.8 km | 5 | Không | {5: 35400} |
| Bike 5.24 km | 5 | Không | {5: 35400} |

Chỉ lần hỏi đầu tiên gọi dịch vụ. Các lần sau dùng chung khóa 5 nên nhận lại giá đã lưu.

## 2. Khóa thiếu loại xe; vì sao không dùng list

Khóa hiện tại chỉ là int(distance_km), không chứa loại xe.

Bike và Car cùng quãng đường có thể dùng chung khóa, khiến Car nhận nhầm giá Bike.

Không dùng list làm khóa vì list có thể thay đổi và không hashable. Dùng tuple:
(distance_km, vehicle).

Ví dụ: (5.2, "Car").

## 3. int hay round

| Quãng đường | int(distance_km) | round(distance_km, 1) |
|---|---:|---:|
| 5.2 | 5 | 5.2 |
| 5.24 | 5 | 5.2 |
| 5.8 | 5 | 5.8 |
| 5.25 | 5 | 5.2 |

- Dùng int: cả bốn giá trị đều thành khóa 5.
- Dùng round: 5.2, 5.24 và 5.25 cùng thành 5.2; 5.8 thành khóa riêng 5.8.

Python sử dụng quy tắc làm tròn riêng khi gặp trường hợp .5, vì vậy round(5.25, 1) cho kết quả 5.2.

## 4. Gọi dịch vụ với quãng đường nào

Theo đặc tả, phải truyền quãng đường đã làm tròn vào service.price().

Nếu truyền quãng đường gốc, giá lưu sẽ phụ thuộc vào lần hỏi đầu tiên của khóa đó.

Ví dụ cùng loại Bike:
- Hỏi 5.2 km trước: giá lưu là 35.400 đồng.
- Hỏi 5.24 km sau: dùng chung khóa 5.2 và nhận 35.400 đồng.

Nếu hỏi 5.24 km trước, dịch vụ tính trên 5.24 km và lưu giá theo quãng đường đó. Khi hỏi 5.2 km sau, kết quả có thể khác.

Vì vậy phải truyền rounded_distance vào dịch vụ.

## 5. clear và clear()

self._cache.clear chỉ lấy tham chiếu đến phương thức clear, không thực thi phương thức.

Python không báo lỗi vì đây là một biểu thức hợp lệ.

Sửa thành:

self._cache.clear()

## 6. Số lần gọi dịch vụ, thời gian tiết kiệm

Sau khi sửa:
- Bike 5.2 km: 1 lần gọi.
- Car 5.2 km: 1 lần gọi.
- Bike 5.8 km: 1 lần gọi.
- Bike 5.24 km: dùng lại giá Bike 5.2 km.
- 1.000 lần hỏi Car 5.2 km: dùng lại cache.
- Sau khi đổi surge và reset: Car 5.2 km gọi lại 1 lần.

Tổng cộng: 4 lần gọi dịch vụ.

Nếu không dùng cache: có 1.005 lần gọi dịch vụ.

Số lần gọi tiết kiệm: 1.005 - 4 = 1.001 lần.

Mỗi lần gọi tốn 300 ms:

1.001 × 300 = 300.300 ms = 300,3 giây.

## 7. Kích thước bộ nhớ đệm

Nếu quãng đường từ 0,1 đến 50 km, bước 0,1 km:
- Có 500 mức quãng đường.
- Có 2 loại xe.
- Tổng số khóa tối đa: 500 × 2 = 1.000 khóa.

Cache không nhất thiết lớn mãi nếu giới hạn quãng đường và loại xe. Nhưng nếu đầu vào không giới hạn, số khóa có thể tăng liên tục.

Có thể dùng giới hạn dung lượng hoặc cơ chế xóa dữ liệu cũ.

Cache không đáng dùng khi:
- Dữ liệu chỉ được hỏi một lần.
- Kết quả thay đổi liên tục.
- Chi phí tính toán thấp hơn chi phí quản lý cache.
- Số lượng khóa quá lớn và ít được sử dụng lại.

## 8. Bộ dữ liệu thử

| Dữ liệu | Kết quả mong đợi | Sau khi sửa |
|---|---|---|
| Bike 5.2 km và Car 5.2 km | Hai giá khác nhau: 35.400 và 90.700 đồng | Đạt |
| Bike 5.2 km và Bike 5.24 km | Cùng khóa 5.2, cùng giá 35.400 đồng | Đạt |
| Hỏi Bike 5.2 km, reset rồi hỏi lại | Dịch vụ được gọi lại, cache được tạo lại | Đạt |
| Đổi surge từ 1.0 lên 1.5 nhưng không reset | Cache vẫn trả giá cũ; cần reset khi surge thay đổi | Đạt |
| Hỏi cùng khóa 1.000 lần | Dịch vụ chỉ được gọi 1 lần | Đạt |
