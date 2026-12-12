---
title: "Script tạo snapshot data cầu thủ"
labels: [wayfinder:task]
status: closed
assignee: claude-script-agent
blocked-by: [001, 002]
---

## Question

Viết script chạy offline tạo file JSON cầu thủ EPL + La Liga từ 2000/01 theo nguồn và chỉ số đã chọn: mỗi cầu thủ có ID, tên hiển thị, các mùa đã đá ở giải nào, chỉ số nổi tiếng. Định dạng phải thêm được giải khác về sau. Có hướng dẫn chạy lại mỗi mùa.

Xong khi: có file JSON trong repo, kiểm tra tay vài cầu thủ quen thấy đúng, ghi số cầu thủ và dung lượng file.

## Resolution

Pipeline nằm ở `pipeline/` (`run.py`, các stage wikidata → transfermarkt → entities → pageviews → build, cache resume được ở `.cache/`, cách chạy lại mỗi mùa ghi trong `README.md`). Ra file `pipeline/out/players.json`, chép sang `web/data/players.json`.

- **Kết quả:** 7.358 cầu thủ (PL 4.330, LL 3.736). File 638 KB, gzip 138 KB. Lượt xem Wikipedia đã lấy đủ cho 1.751 người có sitelinks ≥ 35 (mất khoảng 2,5 tiếng).
- **Kiểm tay đúng:** Henry, Lampard, Ronaldinho, Raúl, Xavi, Messi, Cristiano Ronaldo, Salah, Haaland, Pedri, Bellingham, Lamine Yamal, Dudek. Tên trùng thì thêm năm sinh, ví dụ "Rodri (1996)". Có file override tay `overrides/names.csv`.
- **Lệch so với đề bài:** thêm stage `entities` để lấy tiêu đề enwiki và sitelinks. Sửa luật suy mùa vì có lỗi mùa thừa (Salah 2016). Villarreal 2009/10 và danh sách CLB PL 2025/26, 2026/27 phải khai tay trong `config.py`.
- **Còn hở:** mùa 2012–2025 vẫn tính cả cầu thủ có trong đội hình mà chưa đá phút nào (mỗi mùa 750–900 người thay vì khoảng 550). Mất 475 cầu thủ chỉ có ở Transfermarkt mà không có trên Wikidata. Danh sách CLB 2026/27 cần soát tay.
