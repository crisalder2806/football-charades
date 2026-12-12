---
title: "Giao diện màn Config và màn chơi"
labels: [wayfinder:prototype]
status: closed
assignee: claude-ui-agent
blocked-by: []
---

## Question

Màn Config và màn chơi trên điện thoại nên trông và chạy thế nào để một nhóm bạn cầm lên là chơi được ngay?

Cần chốt bằng prototype HTML thô (data giả):
- Màn Config: chọn Giải (EPL, La Liga), chọn Khoảng mùa giải (2 dropdown, slider hai đầu, hay nút preset như "Hiện tại", "Thập niên 2000"?), Độ khó Dễ/Vừa/Khó, ô tìm kiếm chọn đích danh, nút Bắt đầu. Hiện số cầu thủ trong Bộ bài.
- Màn chơi: tên thật to dễ đọc; nút Shuffle, Quay lại; quay về Config; làm gì khi hết Bộ bài.
- Chống lộ tên khi chuyền máy giữa Người diễn (vd. bấm giữ mới hiện tên, hay hiện luôn)?
- Có lưu lại Config lần trước (localStorage) không.

Kết quả: link prototype trong `prototypes/` và các quyết định UI Vu đã chốt.

## Resolution

Vu muốn giao diện đơn giản và giao cho Claude tự chốt (2026-12-12). Giao diện đã build thành front end thật ở `web/` (index.html, style.css, app.js, không thư viện), không phải bản nháp bỏ đi. Đã kiểm tra ở khung 375×812.

- **Config:** ô chọn giải lấy từ `data.leagues`, nên thêm giải khác không phải sửa UI. Có 2 dropdown Từ mùa / Đến mùa (chọn ngược thì tự đảo), nút chọn độ khó Dễ / Vừa / Khó, dòng "Bộ bài: N cầu thủ", nút Bắt đầu bị khoá khi N = 0. Config lưu trong localStorage.
- **Chọn đích danh:** tìm trên toàn bộ data, không cần gõ dấu (có xử lý ø, æ, ß...), hiện tối đa 8 kết quả. Bấm vào một tên thì mở thẻ đó, sau đó Tiếp chạy tiếp theo Config.
- **Màn chơi (Vu sửa, 2026-12-12):** luôn **nằm ngang**. Khi điện thoại đang cầm dọc, màn chơi tự xoay 90° bằng CSS, nên vẫn chạy khi máy khoá xoay. Màn chơi chỉ có tên thật to, **một nút Shuffle dạng icon tròn nhỏ (48px) ở góc phải dưới** để khỏi bấm nhầm, và link ← Cấu hình nhỏ. Không có bộ đếm, không có Quay lại. Hết Bộ bài thì tự xáo lại (không ra trùng người vừa hiện). Không giấu tên khi chuyền máy.
- **Màn Config khi xoay ngang:** chia 2 cột cho vừa chiều cao. Màn Config không xoay cưỡng bức vì dropdown và bàn phím không xoay theo.
- **Ngưỡng độ khó:** gom vào một khối hằng số đầu `app.js` (`DIFFICULTY`, `CUMULATIVE`, `MIN_SCORE`), chờ ticket "Ngưỡng độ khó Dễ / Vừa / Khó".
- **Data:** schema `{v, generated, leagues, players:[{id, n, s, t:{PL|LL:[năm bắt đầu mùa]}}]}`. Hiện đang dùng data tạm 48 cầu thủ.
- **Chưa kiểm:** iOS Safari thật, bàn phím ảo có che kết quả tìm không. Trùng tên hiển thị trong kết quả tìm cần data thật có hậu tố năm sinh.
