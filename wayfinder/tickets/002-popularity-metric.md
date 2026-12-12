---
title: "Chỉ số nổi tiếng để chia độ khó"
labels: [wayfinder:research]
status: closed
assignee: research-agent-002
blocked-by: []
---

## Question

Dùng chỉ số nào để xếp cầu thủ theo **độ nổi tiếng** (với người xem bóng đá ở VN) làm nền cho Độ khó Dễ/Vừa/Khó?

Ứng viên, ví dụ: số sitelinks Wikipedia trên Wikidata (số ngôn ngữ có bài), lượt xem Wikipedia (Pageviews API), giá trị chuyển nhượng đỉnh trên Transfermarkt, số trận/phút ở giải, số trận đội tuyển, danh hiệu. Có thể ghép nhiều chỉ số.

Cần trả lời:
- Chỉ số nào khớp nhất với cảm giác "ai cũng biết"? Thử trên khoảng 30 cầu thủ quen (Henry, Lampard, Xavi, Messi, Salah, cầu thủ dự bị vô danh...) và xem thứ tự có hợp lý không.
- Có thiên vị cầu thủ gần đây hoặc cầu thủ xưa không (vd. pageviews ưu ái người đang đá)? Bù thế nào?
- Lấy được hàng loạt cho vài nghìn cầu thủ không, công sức và rate limit ra sao, nối được với ID của nguồn data (xem ticket "Nguồn data cầu thủ EPL + La Liga từ 2000/01") không?

Kết quả: chỉ số đề xuất (hoặc công thức), bảng thử 30 cầu thủ, và phân bố sơ bộ (bao nhiêu người ở top 200, 500, 1000). Ghi vào `research/popularity-metric.md`.

## Resolution

Điểm nổi tiếng nên ghép từ hai chỉ số, cả hai đều khoá theo Wikidata QID: `điểm = 3·log10(sitelinks_wp) + log10(pv_en 12 tháng)`. `sitelinks_wp` là số bản Wikipedia có bài về cầu thủ, `pv_en` là lượt xem en.wikipedia trong 12 tháng gần nhất. Test trên 40 cầu thủ, từ Henry tới cầu thủ dự bị vô danh, công thức xếp đúng mọi cặp theo mức nổi tiếng gán tay. Dùng sitelinks đơn lẻ thì sai 9 cặp, pageviews đơn lẻ sai 5 cặp. Mức nổi tiếng gán tay này là phán đoán của agent nên Vu cần xem lại.

- **Những gì loại bỏ:** pageviews vi.wikipedia, vì 11 trên 40 người không có bài tiếng Việt. Loại cả số trận ở giải, vì nó đo độ bền chứ không đo độ nổi tiếng. Pageviews cộng dồn mọi thời gian bị lỗi khi bài đổi tên.
- **Thiên vị cầu thủ gần đây:** sitelinks được trọng số cao để bù, nhưng bản thân sitelinks vẫn ưu cầu thủ mới. Nếu chơi thử thấy sao cũ bị rớt khỏi Dễ, cách chữa là xếp hạng trong từng nhóm 5 năm và thêm file override tay.
- **Lấy hàng loạt:** một truy vấn SPARQL ra 23.157 cầu thủ EPL/La Liga kèm sitelinks trong khoảng 15 giây. Pageviews bị giới hạn tốc độ khoảng 0,19 lượt gọi/giây, nên chỉ lấy cho nhóm sitelinks ≥ 35 (khoảng 1.500 đến 2.000 người), chạy qua đêm và có cache.
- **Ngưỡng gợi ý:** Dễ ≥ 11,1 (khoảng top 200 đến 300), Vừa từ 9,8, còn lại là Khó. Ticket "Ngưỡng độ khó Dễ / Vừa / Khó" sẽ chốt.

Chi tiết, bảng test và nguồn: [../research/popularity-metric.md](../research/popularity-metric.md). Script ở `research/scripts/popularity_*`.
