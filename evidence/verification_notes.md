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

## Cập nhật từ CSV người dùng ngày 2026-11-30

Đã nhập review.csv người dùng xuất từ công cụ HTML: đủ 39 sample_id, nhãn,
lý do và người kiểm. CSV ghi Vũ Tiến Vinh cho ảnh 1–19, Lê Văn Khởi cho ảnh 20–39.
Tên đã điền sẵn theo phân công; lý do có thể dùng lại đề xuất. Việc nhập này ghi nhận
các xác nhận trong CSV, không khẳng định hai thành viên đã gán nhãn độc lập.

Một ca đổi từ true sang false: img-3dae62a78a8546a6 (baseline hạng 19).
Nhãn Codex ban đầu giữ ở codex_initial_review.csv; nhãn hiện tại ở review.csv.
Sau cập nhật: baseline 12/20, proposed 8/20, chênh lệch −20 điểm phần trăm.
Không đổi danh sách top-K, mô hình, prompt hoặc nhóm cảnh. Demo thực tế chưa ghi nhận.
Checksum file CSV và chi tiết thay đổi ở team_review_import.json.

## Trạng thái bàn giao

Khởi xác nhận ngày 2026-11-30 rằng lớp chọn một số nhóm demo do giới hạn thời gian. Nhóm đã chuẩn bị slide và kịch bản trình bày, phần thực nghiệm và báo cáo được chốt completed. Chưa ghi nhận buổi demo thực tế của nhóm.
