# Ghi chú xác minh

Hai danh sách top-K được khóa trước khi ghi review.csv. 39 ảnh khác nhau được
hiển thị theo thứ tự hash của sample_id, trên năm bảng ảnh không ghi tên phương pháp.
Codex xem toàn bộ năm bảng, mở ảnh gốc cho các chi tiết khó và phóng các vùng nhỏ
ở các ảnh số 1, 9, 14, 23, 25, 36 theo thứ tự kiểm. Nhãn không lấy từ điểm CLIP.

Đây là kiểm bằng AI có khả năng nhìn ảnh, không phải biên bản hai người gán nhãn
độc lập. Những trường hợp không đủ bằng chứng được ghi false kèm lý do theo tiêu
chí đã chốt; nhóm cần rà soát các ca nhỏ/nhòe. Không đổi prompt sau khi xem nhãn.

scene-est-001 đến scene-est-039 là nhóm bối cảnh tạm trong tập đã chọn, không phải
ID cảnh nguồn. Không chứng minh độc lập theo video. Cả 39 nhóm đang là singleton
vì chưa thấy cặp bối cảnh trùng rõ cần gộp; nên ưu tiên bổ sung metadata nguồn.
