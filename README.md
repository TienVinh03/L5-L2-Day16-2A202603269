# Day 16 · Đề B · Tìm người đi bộ trong ảnh giao thông

**Lê Văn Khởi — 2A202603290 · Vũ Tiến Vinh — 2A202603269**

Mã nội bộ: `NHOM-KHOI-VINH` (đổi nếu lớp đã cấp mã nhóm khác).

**Câu hỏi:** Với cùng ngân sách kiểm 20 ảnh, mô tả chi tiết kết hợp mô tả đối lập có tìm đúng ảnh có người đi bộ tốt hơn một mô tả ngắn không?

Báo cáo đề B được viết trong README này, gồm vấn đề, dữ liệu, phương pháp, kết quả, phân tích lỗi và đóng góp. Kết quả chi tiết ở [RESULTS.md](RESULTS.md), phân tích ca sai ở [ERROR_ANALYSIS.md](ERROR_ANALYSIS.md), cấu hình ở [config.json](config.json) và thông tin nộp ở [submission.json](submission.json).

Slide thuyết trình có ảnh và ghi chú lời nói tại [slides_day16_B.html](slides_day16_B.html). Tải file HTML về, mở bằng Chrome hoặc Edge, dùng phím trái/phải chuyển trang và N xem ghi chú.

## Vấn đề và nghiên cứu

Kho ảnh đường phố có nhiều người ngồi trên xe máy. Bài tìm ảnh có ít nhất một người thật đi bộ hoặc đứng trên mặt đất, kể cả vỉa hè. Không yêu cầu chứng minh chuyển động bằng ảnh tĩnh.

**Tiêu chí đúng:** nhìn rõ ít nhất một người thật đi bộ hoặc đứng trên mặt đất trong cảnh đường phố. Chỉ có người ngồi trên xe, hình quảng cáo, phản chiếu hoặc người quá mơ hồ để xác nhận thì không đủ bằng chứng. Ghi lý do cho từng ảnh đã kiểm.

Tình huống người đi bộ ban đêm từng được cân nhắc. Khảo sát 32 ảnh ban đầu cho thấy cảnh ban ngày, nên tình huống trên được chốt trước truy xuất. Các ảnh đã xem và mọi bản sao pixel của chúng đều ở dev. Mã Drive lưu tại [pilot_ids.json](evidence/pilot_ids.json).

CLIP mã hóa ảnh và văn bản để tính tương đồng. Hai phương pháp dùng cùng mô hình:

| Phương pháp | Cách xếp hạng |
|---|---|
| Baseline | Cosine với câu `a pedestrian in a street` |
| Proposed | Trung bình cosine với ba mô tả mục tiêu trừ cosine lớn nhất với ba mô tả đối lập |

Các mô tả đầy đủ ở config. Giả thuyết: mô tả đối lập giảm nhầm người đi xe thành người đi bộ. Không huấn luyện lại. Điểm tương đồng không phải xác suất ảnh đúng.

Tài liệu kỹ thuật:

- [CLIP: mã nguồn và ví dụ chuẩn hóa đặc trưng, tính tương đồng](https://github.com/openai/CLIP).
- [Learning Transferable Visual Models From Natural Language Supervision](https://arxiv.org/abs/2103.00020).

Chưa đo độ phổ biến bằng một mẫu ngẫu nhiên có xác minh riêng; top-K không chứng minh tình huống hiếm trong toàn kho.

## Dữ liệu và quyền sử dụng

Snapshot ngày **2026-11-30, Asia/Saigon**. Ba nguồn được sử dụng:

| Nguồn | Link |
|---|---|
| 180anhGiaoThongBinhThuong | [Drive](https://drive.google.com/drive/folders/1Jr9deXKCq8qmtY1ljo8fsvIFpS8LfLKG) |
| 838 ảnh đạt chuẩn | [Drive](https://drive.google.com/drive/folders/1jjD1BGxkRXxMjemgEqrA5iJAnUbcKicp) |
| Biển báo + đèn giao thông | [Drive](https://drive.google.com/drive/folders/1rD0XzjG7JytrmjhU58BdjfPtzq9bfFfC) |

Bỏ caKHo khỏi phạm vi theo yêu cầu nhóm; thư mục này không đóng góp ảnh vào lần chạy đã báo cáo. **Đã tải 1.373 tệp ảnh; còn 953 ảnh khác nhau, gồm 136 dev và 817 pool; không có ảnh tải lỗi.** Trạng thái từng nguồn ở [source_status.json](evidence/source_status.json); số ảnh sau làm sạch ở [data_summary.json](evidence/data_summary.json).

Quy trình chuẩn bị:

1. Liệt kê đệ quy thư mục con, tải ảnh gốc, loại tệp CSV/JSON khỏi kho ảnh.
2. Kiểm ảnh đọc được; tính SHA256 bytes và SHA256 của pixel RGB kèm kích thước.
3. Gộp bản sao pixel chính xác giữa các thư mục; giữ nguồn ở inventory.
4. Giữ riêng ảnh khảo sát; bổ sung dev khi 32 bit đầu pixel SHA256 chia 10 dư 0. Phần còn lại là pool chung.
5. Chốt mô tả trước khi xem top-K. Không điều chỉnh prompt theo kết quả xác minh top-K.

**Giới hạn:** không có mã cảnh/video/chuyến nguồn đã xác minh, nên manifest dùng `group_id=unknown`. Chưa bảo đảm tách hoàn toàn ảnh gần trùng hoặc cùng chuyến giữa dev và pool. Không coi đây là kiểm thử độc lập theo chuyến hoặc bằng chứng tổng quát hóa sang địa điểm mới. Dev chỉ khảo sát phạm vi, không huấn luyện.

Nguồn, quyền, ngày kiểm và checksum tại [data_manifest.csv](data_manifest.csv). Người dùng xác nhận được dùng cho lab và đăng ảnh minh họa; xem [rights.md](evidence/rights.md). Không gán giấy phép công khai cho toàn kho. Ảnh gốc nằm trong `data/`, ngoài Git; repo chỉ chứa bảng ảnh minh họa đã chọn. Thông tin và giấy phép mô hình tham khảo [model card](https://huggingface.co/openai/clip-vit-base-patch32).

## Cài đặt và chạy lại

Yêu cầu Python 3.11, CPU hoặc GPU hỗ trợ PyTorch. Phiên bản thực chạy và thiết bị ở [run_metadata.json](evidence/run_metadata.json). Cài bản PyTorch phù hợp nếu môi trường chưa có. Lần đầu cần mạng để tải ảnh và checkpoint.

```bash
python -m pip install -r requirements.txt
python scripts/prepare_data.py
python scripts/retrieve.py --batch-size 32
```

Kiểm `evidence/review.csv` bằng bảng ảnh trong `outputs/private/`; mở ảnh gốc nếu chi tiết nhỏ. Nhãn hiện tại lấy từ CSV người dùng xuất sau xác nhận trong HTML ngày 2026-11-30. Đề xuất Codex ban đầu được giữ riêng ở evidence/codex_initial_review.csv. Một ảnh có mặt trong cả hai danh sách dùng chung một nhãn. Chưa kiểm thì để trống, không coi là false.

```bash
python scripts/evaluate.py
```

Kiểm tra mã: `python -m unittest discover -s tests -v` (6 kiểm tra gồm mẫu số, nhãn dùng chung, cấu hình bị đổi, nhãn trùng, LF/CRLF và tên tiếng Việt trên console Windows). Đã kiểm thêm loại trùng pixel, loại ảnh khảo sát khỏi pool, đủ 40 dòng chọn và các link minh chứng.

Có thể mở [day16_B.ipynb](day16_B.ipynb) từ gốc repo và chạy theo thứ tự. Notebook điều phối các script; không có output giả.

Để lấy đúng snapshot đã nộp từ manifest, chạy lệnh dưới đây sau khi chuẩn bị môi trường. Script kiểm SHA256 của bytes, mã pixel và hash pool rồi tạo `data/samples.json`. Có thể thêm `--cache-dir` trỏ tới thư mục ảnh có sẵn để tái dùng file trùng checksum.

```powershell
python scripts/restore_snapshot.py
```

Lệnh `prepare_data.py` phía trên dùng để liệt kê nguồn Drive hiện hành. Với bài đã khóa kết quả, dùng `restore_snapshot.py` để lấy đúng các ID và cách chia dev/pool trong manifest.


**Demo ngắn:** xem bảng ảnh và chạy evaluate.py để tạo lại P@20 từ nhãn. Truy xuất lại cần ảnh gốc. Script bảo vệ danh sách đã khóa nếu thứ hạng thay đổi. Drive có thể thay đổi; đối chiếu manifest và checksum trước khi so với snapshot cũ.

## Đối chứng và kết quả

**Sau khi nhập CSV xác nhận của người dùng ngày 2026-11-30:** baseline **12/20 (60%)**, proposed **8/20 (40%)**, chênh lệch **−20 điểm phần trăm**. Có một nhãn đổi từ true sang false: `img-3dae62a78a8546a6` (ảnh 9 trong công cụ, baseline hạng 19). Xem [biên nhận nhập CSV](evidence/team_review_import.json).

- Cùng pool, cùng CLIP ViT-B/32, cùng K=20 và cùng quy tắc xác minh.
- Chuẩn hóa L2; tính cosine; điểm bằng nhau sắp theo sample_id. Seed 16 và checkpoint cố định.
- Khóa top-K trong [topk_locked.json](evidence/topk_locked.json) trước khi gán nhãn.
- Trộn thứ tự ảnh cần kiểm theo hash; bảng kiểm riêng không hiển thị tên phương pháp. Đề xuất ban đầu do Codex; nhãn hiện tại lấy từ file CSV người dùng xuất sau xác nhận. Tên người kiểm được điền sẵn theo phân công và lý do có thể dùng gợi ý; không coi đây là hai lượt gán nhãn độc lập.
- **Precision@20 = số ảnh đúng trong top 20 / 20**. Chưa kiểm đủ K thì chưa báo P@K.

Xem [bảng kết quả](RESULTS.md), [số liệu](evidence/metrics.json), [danh sách nộp](evidence/selected.csv), [lý do xác minh](evidence/review.csv), [điểm xếp hạng](evidence/ranking.csv).

Nhóm cảnh trong kết quả là **ước lượng bằng mắt**, không phải mã cảnh/video nguồn đã xác minh. Không rõ thì ghi unknown.

| Baseline | Proposed |
|---|---|
| ![Baseline 1–8](evidence/examples/baseline-01.jpg) | ![Proposed 1–8](evidence/examples/proposed-01.jpg) |
| ![Baseline 9–16](evidence/examples/baseline-02.jpg) | ![Proposed 9–16](evidence/examples/proposed-02.jpg) |
| ![Baseline 17–20](evidence/examples/baseline-03.jpg) | ![Proposed 17–20](evidence/examples/proposed-03.jpg) |

## Phân tích lỗi và bước tiếp theo

Các ca sai thực tế ở [ERROR_ANALYSIS.md](ERROR_ANALYSIS.md). Giới hạn phương pháp:

- CLIP resize/crop ảnh: người nhỏ hoặc sát rìa có thể khó nhận diện.
- Mô tả đối lập có người đi xe có thể trừ điểm cả ảnh vừa có người đi bộ vừa có xe máy.
- Chỉ đánh giá một tình huống, một K, một checkpoint; không kết luận phương pháp luôn tốt hơn.
- Chưa xác minh toàn kho nên không báo recall hoặc accuracy toàn tập.
- Các ảnh cùng cảnh có thể làm kết quả tập trung. Cần ID chuyến và kiểm theo cảnh trong lần tiếp theo.

Nếu thử prompt mới, dùng dev và tạo thí nghiệm mới, giữ nguyên kết quả lần này.

## Hướng dẫn rà soát nhãn và demo thực tế

**Cách trực quan:** tải [review_day16_B.html](review_day16_B.html) bằng nút Download raw file của GitHub, rồi mở bằng Chrome/Edge. File chứa sẵn 39 ảnh, chạy ngoại tuyến, không cần Python hay đăng nhập để nhận xét.

1. Người kiểm được điền sẵn: **Vinh ảnh 1–19, Khởi ảnh 20–39**; nhãn Đạt/Không đạt theo đề xuất Codex. Xem ảnh, sửa nếu cần rồi bấm **Xác nhận & ảnh tiếp**. Để trống nhận xét để dùng lý do gợi ý.
2. Bấm **Lưu bản dự phòng** để giữ tiến độ thành file JSON. **Mở bản dự phòng** để tiếp tục trên trình duyệt/máy khác; thao tác này thay tiến độ hiện tại, không tự gộp hai người.
3. Bấm **Xuất review.csv**. Chép CSV tải về vào `evidence/review.csv`, rồi chạy `python scripts/evaluate.py`.

Tiến độ chỉ lưu trong trình duyệt hiện tại khi được hỗ trợ; nên tải bản dự phòng sau mỗi buổi. Ảnh chưa xác nhận có verified để trống khi xuất CSV. Công cụ không tự sửa repo/GitHub. Tên người kiểm và nhãn đề xuất được điền sẵn nhưng chưa được tính là đã kiểm cho tới khi người dùng bấm xác nhận. Tiến độ đã xác nhận trước đó được giữ nguyên; bản nháp cũ chỉ bổ sung các ô trống, không ghi đè nội dung đã nhập. Nếu nhận xét trống và nhãn trùng Codex, dùng lý do Codex; nếu nhãn khác, dùng câu xác nhận theo nhãn bạn chọn để tránh sao chép lý do mâu thuẫn. Nhận xét tự nhập luôn được giữ nguyên.

Tạo lại HTML sau khi có ảnh gốc: `python scripts/build_reviewer.py`. Kiểm logic giao diện: `node tests/test_reviewer.cjs`.


### 1. Phân công đề xuất, chưa phải đóng góp đã thực hiện

- Vinh kiểm các ảnh số 1–19 trong bảng dưới; Khởi kiểm các ảnh số 20–39.
- Sau đó đổi chéo các ca khó hoặc bất đồng. Nếu cả hai cùng xem và thống nhất thì ghi cả hai tên.
- Không thay câu mô tả hoặc danh sách top-K trong lần rà soát nhãn này.

### 2. Xem và sửa nhãn

Có **39 ảnh khác nhau**, dùng chung cho **40 kết quả** của hai phương pháp.
Bấm **Ảnh gốc** trong bảng dưới. Xem toàn ảnh, phóng to vùng có người; không suy từ điểm CLIP.
Có thể dùng bảng ảnh ở evidence/examples để định vị, nhưng ảnh gốc mới là căn cứ kiểm chi tiết.

Quy tắc giữ nguyên từ trước thí nghiệm:

| Giá trị trong verified | Khi nào điền |
|---|---|
| `true` | Nhìn rõ ít nhất một người thật đi bộ hoặc đứng trên mặt đất trong cảnh đường phố, kể cả vỉa hè. |
| `false` | Đã xem nhưng không đáp ứng tiêu chí: chỉ có người ngồi trên xe, người ngồi trong quán, ma-nơ-canh, hình quảng cáo; hoặc quá mờ để xác nhận. Ghi rõ lý do chưa đủ bằng chứng. |
| Để trống | Chưa kiểm hoặc chưa thống nhất nhãn. Script sẽ ghi kết quả chưa đầy đủ, không tự tính là false. |

Không cần thấy người đang chuyển động. Một ảnh có cả người đi xe và người đứng trên vỉa hè vẫn là true.
Khi chỉ có người ngồi ở quán thì false vì tình huống đã chốt yêu cầu đứng hoặc đi bộ.

Mở **evidence/review.csv** bằng Excel (nếu chữ lỗi: Data → From Text/CSV, chọn UTF-8)
hoặc trình soạn thảo. Chỉ sửa các trường sau rồi lưu **CSV UTF-8**, giữ tiêu đề cột:

- `verified`: true/false hoặc trống theo bảng trên.
- `reason`: viết điều nhìn thấy và vị trí; ví dụ “Người áo trắng đứng trên vỉa hè bên phải”.
- `reviewer`: tên người thực sự kiểm; ví dụ `Lê Văn Khởi` hoặc `Lê Văn Khởi; Vũ Tiến Vinh`.
- `scene_id`: giữ mã tạm nếu đồng ý; hai ảnh cùng bối cảnh rõ thì dùng chung mã. Không xác định được thì `unknown`.

Không đổi sample_id, không xóa dòng, không sửa trực tiếp selected.csv hoặc metrics.json.
Các mã scene-est hiện tại là ước lượng, không phải bằng chứng các ảnh thuộc các chuyến độc lập.
Dòng CSV mẫu sau minh họa cách ghi sau khi đã tự xem đúng ảnh:

```csv
sample_id,verified,reason,scene_id,reviewer
img-996368a0ba3c07f9,true,Người mặc đồ trắng đứng trên vỉa hè bên phải,scene-est-028,Vũ Tiến Vinh
```

Bảy ca cần ưu tiên phóng ảnh và trao đổi: **1, 14, 23, 25, 33, 34, 36**.
Nhãn bên dưới là nhãn Codex ban đầu để tham khảo; đừng chỉ chép lại mà chưa mở ảnh.

<details>
<summary>Bấm để mở bảng 39 ảnh và link ảnh gốc</summary>

| Số | sample_id | Nhãn ban đầu | Ảnh gốc |
|---:|---|---|---|
| 1 | `img-3861b224c1ba9bc5` | false | [Ảnh gốc](https://drive.google.com/file/d/1IEzkB_QYpn6NQFzpzT2wN0qwrJuKR5Bd/view) |
| 2 | `img-1bffce57dfe74e93` | false | [Ảnh gốc](https://drive.google.com/file/d/1MkgH52E9l9zgcfVxl7hgAshm0B0SumLI/view) |
| 3 | `img-b25fd2e1561f8291` | false | [Ảnh gốc](https://drive.google.com/file/d/1LT3icj9lQQCLDe8OsPYVvk2hRGDgYx1a/view) |
| 4 | `img-876c02ed4cffebd0` | true | [Ảnh gốc](https://drive.google.com/file/d/1gGfI3eG7QGdVUg5mo46k59l6UYNMykIC/view) |
| 5 | `img-f58d4056c742d6e0` | false | [Ảnh gốc](https://drive.google.com/file/d/1K5f4vafIAY-8OFpxcWG2C4BQWZPDsZq9/view) |
| 6 | `img-86f6b66133e1082b` | true | [Ảnh gốc](https://drive.google.com/file/d/1jxbv86S9kxbUzDEtKBcGQCd3LdXPSXFT/view) |
| 7 | `img-3fe87c5ef2f24b2a` | true | [Ảnh gốc](https://drive.google.com/file/d/16EnXQ4Z4zSjqFswHDKl3wtjv2QGw9Kni/view) |
| 8 | `img-3b68a7a642b6d89c` | true | [Ảnh gốc](https://drive.google.com/file/d/1ifO8Z8vM39zJEKlK3ulruhS1j68nyCuf/view) |
| 9 | `img-3dae62a78a8546a6` | true | [Ảnh gốc](https://drive.google.com/file/d/1VJdfH9cNeDs7ENXGsprBiohtt_RmngXt/view) |
| 10 | `img-0aaefa4f8439e0a6` | true | [Ảnh gốc](https://drive.google.com/file/d/1G7-aZ-U248sTxPZ6TuQN8DmnYVwnrFEg/view) |
| 11 | `img-af4c47791e415a6b` | false | [Ảnh gốc](https://drive.google.com/file/d/1df0pqw9pHr81o1jYBhFXAOOApGhRKsSV/view) |
| 12 | `img-e27641bc14b793bf` | true | [Ảnh gốc](https://drive.google.com/file/d/1XIFcCNgLO2GIR6iGBW0Q8x8_pSCg0ItM/view) |
| 13 | `img-e9e3ee294e0bc217` | true | [Ảnh gốc](https://drive.google.com/file/d/16Cw8mPPRE-w-zOUQVKYojYMpFxq9qDye/view) |
| 14 | `img-d9e8f2f95b4156b6` | false | [Ảnh gốc](https://drive.google.com/file/d/1sv7M9aN4cRRvovGObi_TraSvWeDnecQN/view) |
| 15 | `img-3726bbf300ac92e0` | true | [Ảnh gốc](https://drive.google.com/file/d/10v5a_7IiKt3jVMH46aLtqkEq1vZkyFKy/view) |
| 16 | `img-9d0e49c6d612d3bc` | false | [Ảnh gốc](https://drive.google.com/file/d/1ysFr8btLaictb77POh2H8Q30LeAQwIl6/view) |
| 17 | `img-08d1ce2cd0e07479` | false | [Ảnh gốc](https://drive.google.com/file/d/19cqRGyiOFos04rcnefOkOra5As2RDbKI/view) |
| 18 | `img-5aeb509ea75e2c9f` | true | [Ảnh gốc](https://drive.google.com/file/d/1W2FJ5Dez_mYoRFVuK5s0mtXbUrNlwIJP/view) |
| 19 | `img-cbd2bc7e50f45fa0` | true | [Ảnh gốc](https://drive.google.com/file/d/1AJAJm_R-vcvsTp04hCkLFqcrsaetdlUc/view) |
| 20 | `img-fa915641d70d2712` | false | [Ảnh gốc](https://drive.google.com/file/d/1I0OcPLwj_BiFdthL0udKgD44M_5ULGhu/view) |
| 21 | `img-6543d5ce6f8fd1c6` | false | [Ảnh gốc](https://drive.google.com/file/d/11WYDuXxrOD-7d_tWTJ2A02uEvcfGAANV/view) |
| 22 | `img-2f6aeb3241ac0828` | false | [Ảnh gốc](https://drive.google.com/file/d/1uyLEHYoTmGCHgDNVWPsohnAYaX0zev3Y/view) |
| 23 | `img-157ff9428c64ee20` | false | [Ảnh gốc](https://drive.google.com/file/d/19L6NXR6Xatte3JLUba4z_evgfe4Nc9Kg/view) |
| 24 | `img-4f3b80cf3703e330` | false | [Ảnh gốc](https://drive.google.com/file/d/162F_uwUPlJ0hz-4ralDmkfpr6jdD8sYy/view) |
| 25 | `img-887aae91a1be6fe4` | false | [Ảnh gốc](https://drive.google.com/file/d/1OZ_2TcCqvncD_HT_SbmzyJ5MWEOC9Rv2/view) |
| 26 | `img-45c1546771b7daaf` | true | [Ảnh gốc](https://drive.google.com/file/d/18ioUpjON5kJ-U8cbvPaLJuCQoUZumiAL/view) |
| 27 | `img-0af102b9828d7e8f` | true | [Ảnh gốc](https://drive.google.com/file/d/197wf6eAPEYYujqOw15wtX1g0boOyWT6-/view) |
| 28 | `img-996368a0ba3c07f9` | true | [Ảnh gốc](https://drive.google.com/file/d/1c2NKzQj6ruCW3TB1FI9topodnFkBAx0x/view) |
| 29 | `img-a061c4cbd159cbe0` | false | [Ảnh gốc](https://drive.google.com/file/d/1blrGd0bteC1WYmG47nNx5y-rdFu-6x1C/view) |
| 30 | `img-c4ccd7a20b45bb7d` | true | [Ảnh gốc](https://drive.google.com/file/d/1g1p6SQZg_8FGRZeZTMZMz160T50tWzG-/view) |
| 31 | `img-466644b555719c48` | false | [Ảnh gốc](https://drive.google.com/file/d/1Fyjt2ujPW5Zs7eI7ebw3UKCXZhowDEhd/view) |
| 32 | `img-c191c74345c37d40` | true | [Ảnh gốc](https://drive.google.com/file/d/1pHCjOyeo12odun-i7_C0p0LHsMTk7tA7/view) |
| 33 | `img-389e5da5dac690f3` | false | [Ảnh gốc](https://drive.google.com/file/d/1dgEYbz9OfuGtfbC1uGEg4xXAboqlc_xk/view) |
| 34 | `img-8a4432e964b70d8d` | false | [Ảnh gốc](https://drive.google.com/file/d/1CzDS8HZPH6xw_QMCYBXikThZlcLrjrzo/view) |
| 35 | `img-710a2a2b86ca6c31` | true | [Ảnh gốc](https://drive.google.com/file/d/1O3c8qVe7eGxJWvdbfvFBtdE9RpXQgMeH/view) |
| 36 | `img-2fa2d6b7d502187b` | false | [Ảnh gốc](https://drive.google.com/file/d/1rxyG5tAp6NsQny_EEBMMk2bn_uah6EKn/view) |
| 37 | `img-b2d2ffd111350469` | true | [Ảnh gốc](https://drive.google.com/file/d/132KWHd73mlucZBLrGEaKn8W5eG7jWeS-/view) |
| 38 | `img-d80b90069ed9dcd8` | true | [Ảnh gốc](https://drive.google.com/file/d/1s_OlaIG57C_lFJf6zJuQ-iYOmbkUHXeJ/view) |
| 39 | `img-65c6da9190d902cd` | true | [Ảnh gốc](https://drive.google.com/file/d/1DknTGg2Uvf5QfjNob6DD9mrsmnK4RXsf/view) |

</details>

### 3. Tạo lại kết quả từ nhãn đã kiểm

Mở PowerShell trong thư mục repo rồi chạy:

```powershell
python scripts/evaluate.py
```

Không cần tải lại ảnh hoặc chạy lại CLIP cho bước này. Script tạo lại selected.csv,
metrics.json và RESULTS.md từ cùng danh sách đã khóa. Kiểm xem mỗi cách có checked=20.
Nếu còn ô verified trống, hoàn tất kiểm trước khi công bố P@20.
Nếu nhãn thay đổi, cập nhật số liệu và các ví dụ liên quan trong ERROR_ANALYSIS.md;
đối chiếu lại diễn giải 60%/40% hiện tại nếu kết quả mới khác.

### 4. Đóng góp đã ghi nhận

CSV hiện ghi Vinh xác nhận ảnh 1–19 và Khởi xác nhận ảnh 20–39. Chi tiết ở bảng Đóng góp thực tế cuối báo cáo và evidence/team_review_import.json. Các công việc tiếp theo được bổ sung theo thực tế.

### 5. Kịch bản trình bày khi được chọn demo

1. **30 giây:** nêu tình huống và tiêu chí true/false, giới thiệu hai phương pháp.
2. **1 phút:** mở một ảnh đúng, một ảnh nhầm người đi xe và một ảnh khó; giải thích nhãn.
   Có thể dùng baseline hạng 1, baseline hạng 8, proposed hạng 16.
3. **1 phút:** mở review.csv, chỉ ra nhãn/lý do/người kiểm. Chạy `python scripts/evaluate.py` trực tiếp.
4. **1 phút:** mở RESULTS.md vừa tạo. Đọc số đúng/K, P@20 và chênh lệch theo điểm phần trăm.
   Nêu đúng kết quả đang có, kể cả khi proposed kém hơn.
5. **30 giây:** nêu một giới hạn và hướng cải tiến cho thí nghiệm sau.

Khởi có thể trình bày tiêu chí và các ca ảnh, Vinh chạy lệnh và giải thích kết quả;
đây chỉ là phân công gợi ý. Quay màn hình hoặc lưu ảnh chụp nếu lớp yêu cầu minh chứng.
Theo thông tin Khởi cung cấp ngày 2026-11-30, lớp chỉ chọn một số nhóm trình bày do giới hạn thời gian. Kịch bản này và slide được chuẩn bị để dùng nếu nhóm được chọn. Nếu có trình bày thực tế, bổ sung ngày, người trình bày và bằng chứng theo yêu cầu lớp.

Phần thực nghiệm, kiểm ảnh và báo cáo đã hoàn thành, submission.json ghi `completed`. Thông tin nộp link theo thông báo của Lab Coach được thực hiện ở kênh lớp.

## Demo và đóng góp

| Thành viên | MSV | Đóng góp thực tế |
|---|---|---|
| Lê Văn Khởi | 2A202603290 | CSV xuất ghi tên người kiểm cho ảnh 20–39 (20 ảnh); chuẩn bị slide và kiểm tra bản chạy trên máy qua hỗ trợ Codex |
| Vũ Tiến Vinh | 2A202603269 | Tạo repo, cung cấp dữ liệu và thông tin nhóm; CSV xuất ghi tên người kiểm cho ảnh 1–19 (19 ảnh); đã cung cấp CSV để cập nhật kết quả |

Codex hỗ trợ chuẩn bị pipeline, tải/kiểm dữ liệu, chạy mô hình, kiểm ảnh bằng khả năng nhìn ảnh và viết báo cáo. Không coi đó là xác minh độc lập của thành viên nhóm.

Đã nhập đủ 39 nhãn từ CSV xuất và tính lại kết quả 12/20, 8/20. Đã chuẩn bị slide HTML cùng kịch bản giải thích một ca đúng, một ca sai và chạy lại evaluate.py. Theo thông tin Khởi cung cấp, demo tại lớp áp dụng cho một số nhóm được chọn do giới hạn thời gian. Báo cáo hiện chưa ghi nhận buổi demo của nhóm.
