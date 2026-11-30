# Kết quả thực nghiệm

| Phương pháp | Đúng / đã kiểm / K | Precision@K | Nhóm cảnh ước lượng | Cảnh chưa rõ |
|---|---:|---:|---:|---:|
| baseline | 12/20/20 | 60.0% | 20 | 0 |
| proposed | 8/20/20 | 40.0% | 20 | 0 |

Chênh lệch proposed − baseline: **-20.0 điểm phần trăm**.

Các nhóm cảnh là ước lượng từ bối cảnh nhìn thấy, không phải mã chuyến/video đã xác minh.
Người kiểm và ghi chú xác minh được ghi ở cột reviewer trong evidence/review.csv.
Không dùng điểm CLIP làm nhãn đúng/sai. Không suy ra độ hiếm của toàn kho từ top-K.
