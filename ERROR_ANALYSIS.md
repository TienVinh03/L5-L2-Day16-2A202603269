# Phân tích lỗi thực tế

## Kết quả

Trên cùng 817 ảnh, K=20: baseline đúng **12/20 (60%)**, proposed đúng **8/20 (40%)**.
Chênh lệch proposed − baseline **−20 điểm phần trăm**. Hai danh sách có một ảnh chung;
39 ảnh khác nhau đã có nhãn trong CSV người dùng xuất sau xác nhận trên HTML.
CSV ghi Vũ Tiến Vinh cho 19 ảnh và Lê Văn Khởi cho 20 ảnh; tên được điền sẵn theo
phân công, lý do có thể dùng đề xuất Codex. Đây không phải hai lượt gán nhãn độc lập.

So với đề xuất Codex ban đầu (baseline 13/20), ảnh `img-3dae62a78a8546a6`
được đổi từ true sang false vì người kiểm ghi chưa đủ bằng chứng. Ảnh này ở baseline
hạng 19, không thuộc proposed top 20. Giữ nguyên lựa chọn của người dùng; không sửa
prompt hay top-K. Bản nhãn ban đầu lưu tại evidence/codex_initial_review.csv.

Giả thuyết cách cải tiến tốt hơn **không được ủng hộ trong lần chạy này**. Không sửa
prompt sau khi xem top-K để làm đẹp số liệu. Không báo ý nghĩa thống kê từ mẫu nhỏ này.

## Các ca minh họa

| Ca | Kết quả quan sát | Giải thích |
|---|---|---|
| Baseline hạng 1, `img-996368a0ba3c07f9` | Đúng: người mặc đồ trắng đứng ở góc vỉa hè | Một người rõ trên nền đường phố; không cần suy ra chuyển động. |
| Baseline hạng 8, `img-fa915641d70d2712` | Sai: những người nhìn rõ ngồi trên xe máy | Đặc trưng người xuất hiện nhưng sai quan hệ với phương tiện. |
| Proposed hạng 4, `img-466644b555719c48` | Sai: mặt tiền cửa cuốn, không thấy người | Công thức margin có thể ưu tiên cảnh ít giống người đi xe dù không có người đi bộ. |
| Proposed hạng 16, `img-1bffce57dfe74e93` | Sai: ma-nơ-canh trước cửa hàng; người thật trong quán đang ngồi | Hình người trong bối cảnh vỉa hè không đồng nghĩa người thật đứng/đi bộ. |
| Proposed hạng 3, `img-45c1546771b7daaf` | Đúng: hai người đứng/đi sát lề cạnh ô tô trắng | Cách cải tiến vẫn tìm được một số ca đúng mà baseline top 20 không lấy. |

Ảnh theo thứ tự hạng nằm ở [examples](evidence/examples/). Lý do từng ảnh và mã
nhóm cảnh tạm ở [review.csv](evidence/review.csv); thứ hạng ở [topk_locked.json](evidence/topk_locked.json).

## Vì sao proposed giảm chất lượng?

Công thức `mean(positive) − max(negative)` thưởng cho việc ít giống mô tả đối lập.
Một ảnh vắng người hoặc cửa hàng đóng cửa có thể có điểm đối lập thấp và được đẩy
lên cao, dù không có người đi bộ. Đây là giải thích phù hợp với các ca sai quan sát,
chưa phải một kết luận nhân quả đã được kiểm bằng ablation.

Một ảnh vừa có người đi bộ vừa có người đi xe máy cũng có thể bị trừ điểm cao.
Mô tả đối lập có thể loại cả các ảnh có ích trong bối cảnh giao thông hỗn hợp.

## Các ca có thể trao đổi trong demo

`img-3861b224c1ba9bc5`, `img-d9e8f2f95b4156b6`, `img-157ff9428c64ee20`,
`img-887aae91a1be6fe4`, `img-389e5da5dac690f3`, `img-8a4432e964b70d8d`,
`img-2fa2d6b7d502187b` có người nhỏ, bóng tối, nhòe hoặc tư thế khó xác nhận.
Các ca này đã kiểm và ghi false do **chưa đủ bằng chứng đáp ứng tiêu chí**; không
khẳng định ảnh tuyệt đối không có người. Nhóm nên xem ảnh gốc từ URL trong manifest,
đối chiếu tiêu chí và cập nhật lý do nếu sửa nhãn. Sau đó chạy lại evaluate.py.

## Nhóm cảnh

39 ảnh được xếp vào 39 nhóm bối cảnh tạm theo quan sát các bảng ảnh: chưa phát hiện
cặp có bối cảnh trùng rõ để gộp. Mỗi phương pháp có 20 nhóm tạm. Đây không chứng minh
20 cảnh/chuyến độc lập. Mã chuyến/video nguồn chưa có nên manifest vẫn ghi unknown;
không sử dụng các nhóm ước lượng này để tuyên bố không rò rỉ giữa dev và pool.

## Bước tiếp theo

1. Nhóm đã xuất đủ 39 nhãn; dùng các ca chưa rõ để trao đổi và giải thích trong demo.
2. Trong **thí nghiệm mới**, thử yêu cầu điểm mục tiêu tối thiểu hoặc giảm trọng số
   đối lập; chọn tham số trên dev, không dùng nhãn top-K của lần này để báo kết quả mới.
3. Thử detector người như bước kiểm phụ, vẫn phân biệt người đi bộ với người đi xe.
4. Bổ sung ID video/cảnh và kiểm độ hiếm trên mẫu ngẫu nhiên riêng; nếu chọn tình huống
   khác, cần giao thức và kết quả riêng.
5. Giữ cùng K và cùng kho cho hai cách trong mọi lần so sánh.
