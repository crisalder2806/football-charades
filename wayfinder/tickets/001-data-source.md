---
title: "Nguồn data cầu thủ EPL + La Liga từ 2000/01"
labels: [wayfinder:research]
status: closed
assignee: research-agent-001
blocked-by: []
---

## Question

Lấy danh sách cầu thủ đã đá **Premier League** và **La Liga** từng mùa, từ **2000/01 đến nay**, từ nguồn nào để script offline xuất ra snapshot JSON?

Cần so sánh các ứng viên, ví dụ: Wikidata (SPARQL), dataset Transfermarkt công khai (vd. `dcaribou/transfermarkt-datasets`), FBref, worldfootball.net, Kaggle, football-data.org / API-Football (gói free), openfootball, các trang squad trên Wikipedia. Với mỗi nguồn:
- Độ phủ: đủ hai giải và đủ các mùa từ 2000/01 không? Có biết cầu thủ đá mùa nào cho CLB nào không, hay chỉ có đội hình đăng ký?
- **Tên hiển thị:** có tên thường gọi (Ronaldinho, Pedri) chứ không chỉ tên đầy đủ? Dấu tiếng Tây Ban Nha có giữ không? Phân biệt được hai cầu thủ trùng tên không?
- Có ID ổn định để nối với chỉ số nổi tiếng (xem ticket "Chỉ số nổi tiếng để chia độ khó") không?
- Giấy phép, rate limit, có cần key, công sức viết script, chạy lại mỗi mùa có dễ không.
- Dung lượng ước tính của JSON khi chỉ giữ những field cần.

Kết quả: bảng so sánh, một nguồn (hoặc tổ hợp) đề xuất kèm lý do, và một mẫu nhỏ đã kéo thử (vài chục cầu thủ) để chứng minh làm được. Ghi vào `research/data-source.md`.

## Resolution

Không nguồn miễn phí nào một mình phủ đủ EPL và La Liga từ 2000/01, nên ghép hai nguồn:

- **Wikidata (SPARQL) làm xương sống.** Phủ đủ 27 mùa ở cả hai giải, có QID, có tên thường gọi lấy từ tiêu đề bài enwiki ("Ronaldinho", "Pedri", "Xavi"), có ngày sinh, giấy phép CC0, không cần key. Nhược điểm là Wikidata chỉ ghi cầu thủ thuộc đội hình, không ghi ra sân thật, nên dư khoảng 35–55% người chưa đá trận nào. Độ phủ cũng giảm ở các mùa gần đây: 2023–25 chỉ tìm ra 70–77% cầu thủ đá chính.
- **Dataset Transfermarkt của dcaribou là lớp "đã ra sân thật" cho 2012/13–2025/26.** Nối với Wikidata qua P2446 khớp gần 100%. Dataset này không có mùa 2026/27 (ngừng cập nhật từ 7/2026) và không có cầu thủ giải nghệ trước 2012.
- **Mùa 2026/27:** khai danh sách CLB bằng tay, có thể gộp thêm mục "Current squad" trên Wikipedia (11% dòng không tìm ra bài).
- **Tên hiển thị:** lấy tiêu đề enwiki bỏ phần trong ngoặc, có file override tay. Khoảng 1,5% bị trùng tên, khoá nội bộ luôn là QID.
- **Kích thước:** lần chạy đầy đủ ra 9.619 cầu thủ, 46.784 dòng cầu thủ–mùa. JSON khoảng 1,2 MB, gzip khoảng 230 KB.
- **Loại bỏ:** FBref, worldfootball.net, Transfermarkt trực tiếp (chặn bot), football-data.org (gói free không có đội hình), openfootball (chỉ có kết quả trận).
- **Rủi ro:** Wikidata Query Service hay lỗi, cần retry kèm cache. Chạy đủ 54 truy vấn mất khoảng 35 phút.

Chi tiết: [../research/data-source.md](../research/data-source.md). Pipeline chính: `research/scripts/build_snapshot.py`. Mẫu: `research/samples/`.
