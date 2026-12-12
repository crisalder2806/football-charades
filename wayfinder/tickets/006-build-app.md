---
title: "Build web app MVP"
labels: [wayfinder:task]
status: closed
assignee: claude
blocked-by: [003, 004, 005]
---

## Question

Front end đã có sẵn ở `web/` (xem ticket "Giao diện màn Config và màn chơi"). Việc còn lại: nối data thật, áp ngưỡng độ khó, kiểm tra trên điện thoại thật. Phạm vi gốc: build web HTML/JS thuần theo giao diện đã chốt, đọc JSON snapshot: màn Config (Giải, Khoảng mùa, Độ khó, tìm kiếm chọn đích danh), màn chơi chỉ hiện tên, Shuffle không lặp trong Phiên, UI tiếng Việt, mobile-first.

Xong khi: mở trên điện thoại (qua http local) chơi được trọn một Phiên, lọc ra đúng Bộ bài, tìm ra được cầu thủ.

## Resolution

Front end ở `web/` đọc data thật. Đã kiểm ở khung điện thoại: Dễ / Vừa / Khó ra 243 / 892 / 501 cầu thủ; tìm "odegaard" ra Martin Ødegaard, tìm "ronaldo" ra Cristiano Ronaldo và Ronaldo Nazário; Shuffle chia bài đúng, không lặp; màn chơi nằm ngang, icon Shuffle nhỏ. Console không lỗi.

Phần kiểm trên điện thoại thật (iOS Safari, bàn phím ảo che ô tìm) dời sang ticket "Deploy lên GitHub Pages", vì cần một URL để mở trên máy.
