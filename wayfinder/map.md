---
title: "Charade cầu thủ: MVP web game"
labels: [wayfinder:map]
tracker: local-markdown
tickets: ./tickets/
---

# Charade cầu thủ: MVP web game

## Destination

Một **bản MVP chơi được trên điện thoại**: web tĩnh (HTML/JS thuần) có màn Config và màn chơi, data cầu thủ **Premier League + La Liga từ mùa 2000/01** đóng gói sẵn, đã deploy và có URL để mở chơi với bạn bè.

Map này **chở luôn phần thực thi** (Vu chốt lúc lập map, 2026-12-12): các ticket `task` sau khi đủ quyết định sẽ build thật, không chỉ dừng ở spec.

## Notes

- **Game (Vu chốt, 2026-12-12):**
  - Charade **một máy**: Người diễn cầm máy, xem tên, diễn cho cả nhóm đoán. Không timer, không tính điểm.
  - **Màn Config:** chọn Giải (EPL, La Liga), Khoảng mùa giải (từ 2000/01 đến nay), Độ khó (mặc định Dễ). Có **ô tìm kiếm để chọn đích danh** một cầu thủ, khỏi Shuffle; tìm trên toàn bộ data, không bị bộ lọc giới hạn.
  - **Màn chơi:** chỉ hiện **tên** cầu thủ. Màn chơi nằm ngang, chỉ một nút Shuffle; **không lặp** trong một Phiên, hết Bộ bài thì tự xáo lại.
  - Lọc năm = **khoảng mùa giải** (cầu thủ có đá ít nhất một mùa ở giải đã chọn trong khoảng đó), không phải thâm niên.
  - Độ khó dựa trên một chỉ số nổi tiếng; random thuần sẽ ra toàn tên vô danh.
- **Hosting (Vu chốt, 2026-12-12):** GitHub Pages, xem ticket "Deploy lên GitHub Pages".
- **Kỹ thuật (Vu chốt):** HTML/JS thuần, không framework, không backend. Data là **snapshot tĩnh** (JSON) do một script chạy offline tạo ra, chạy lại mỗi mùa.
- **Người chơi:** bạn bè ở VN, mobile-first, UI tiếng Việt, project cá nhân không kiếm tiền.
- **Data model phải mở rộng được** sang Serie A, Bundesliga, Ligue 1 mà không làm lại (xem Out of scope).
- Thuật ngữ: [GLOSSARY.md](../GLOSSARY.md).
- **Skills:** ticket grilling gọi `grilling` + `domain-modeling`; ticket prototype gọi `prototype`; build UI tham khảo `frontend-design`.
- **Commit:** không tự commit; Vu bảo mới commit.

## Decisions so far

<!-- one line per closed ticket -->

- [Nguồn data cầu thủ EPL + La Liga từ 2000/01](tickets/001-data-source.md): Wikidata làm xương sống (đủ 27 mùa, QID, tên thường gọi), cộng dataset Transfermarkt dcaribou để biết ai ra sân thật trong 2012/13–2025/26; mùa 2026/27 vá bằng tay.
- [Giao diện màn Config và màn chơi](tickets/003-ui-prototype.md): giao diện đơn giản đã build thành front end thật ở `web/`; Config có giải, 2 dropdown mùa, độ khó, ô chọn đích danh không cần dấu; màn chơi luôn nằm ngang, chỉ có tên và một nút Shuffle.
- [Ngưỡng độ khó Dễ / Vừa / Khó](tickets/004-difficulty-thresholds.md): chia tầng riêng, Dễ ≥ 11,1 (243 người), Vừa từ 9,8 (892 người), Khó từ 9,0 (501 người); người dưới 9 điểm chỉ tìm được bằng Chọn đích danh.
- [Script tạo snapshot data cầu thủ](tickets/005-data-script.md): pipeline ở `pipeline/` ra 7.358 cầu thủ, gzip 138 KB, đã có lượt xem Wikipedia; chạy lại mỗi mùa theo README.
- [Build web app MVP](tickets/006-build-app.md): `web/` chạy với data thật ở khung điện thoại; phần thử trên máy thật dời sang ticket deploy.
- [Chỉ số nổi tiếng để chia độ khó](tickets/002-popularity-metric.md): điểm = 3·log10(sitelinks Wikipedia) + log10(lượt xem en.wikipedia 12 tháng), khoá theo Wikidata QID, kèm file override tay; ngưỡng gợi ý Dễ ≥ 11,1.

## Not yet specified

- **Cập nhật data mỗi mùa:** chạy script tay hay tự động; xử lý mùa đang đá dở.
- **Kiểm thử với nhóm bạn:** độ khó có hợp không, tên hiển thị có gây tranh cãi không; có thể sinh ticket chỉnh ngưỡng.

## Out of scope

- Serie A, Bundesliga, Ligue 1: sau MVP (Vu, 2026-12-12). Chỉ giữ data model mở rộng được.
- Timer, tính điểm, chế độ nhiều máy.
- Ảnh cầu thủ và dòng gợi ý (CLB, quốc tịch, vị trí): Vu chọn chỉ hiện tên.
- Gọi API bóng đá lúc chơi: đã chọn snapshot tĩnh.
- Song ngữ, public rộng, kiếm tiền.
