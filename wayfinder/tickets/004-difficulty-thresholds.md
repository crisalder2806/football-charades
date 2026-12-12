---
title: "Ngưỡng độ khó Dễ / Vừa / Khó"
labels: [wayfinder:grilling]
status: closed
assignee: vu
blocked-by: [001, 002]
---

## Question

Với chỉ số nổi tiếng đã chọn và data thật của hai giải, cắt Dễ / Vừa / Khó ở đâu? Độ khó là các tầng riêng (Khó chỉ gồm người ít nổi tiếng) hay cộng dồn (Khó gồm cả người Dễ)? Có bỏ hẳn những cầu thủ quá vô danh khỏi data không?

Làm cùng Vu trên danh sách mẫu thật lấy từ ticket "Nguồn data cầu thủ EPL + La Liga từ 2000/01" và ticket "Chỉ số nổi tiếng để chia độ khó".

## Resolution

Vu chốt trên data thật (7.358 cầu thủ), ngày 2026-12-12:

- **Tầng riêng, không cộng dồn:** Dễ ≥ 11,1 (243 người: Messi, Gerrard, Scholes, Bergkamp, Van Nistelrooy...). Vừa từ 9,8 đến dưới 11,1 (892 người: Pires, Zola, Makélélé, Defoe...). Khó từ 9,0 đến dưới 9,8 (501 người: Ndombele, Koné, Malouda...).
- **Điểm dưới 9 (khoảng 5.700 người, gần như vô danh) không có trong mức nào.** Họ vẫn nằm trong data nên vẫn tìm được bằng "Chọn đích danh".
- **Sao cũ không bị đánh giá thấp như lo ngại:** Gerrard #45, Owen #61, Shearer #86, Keane #122, Scholes #178. Chưa cần xếp hạng theo nhóm 5 năm.
- Hằng số nằm ở `DIFFICULTY` đầu `web/app.js`, với `CUMULATIVE = false`. Vu đã cân nhắc "chỉ top ~100" và "cho hết vào Khó" rồi đổi ý.
