---
title: "Deploy lên GitHub Pages"
labels: [wayfinder:task]
status: open
assignee:
blocked-by: [006]
---

## Question

Đưa thư mục `web/` lên GitHub Pages để có URL mở chơi trên điện thoại.

Cần làm:
- Tạo repo GitHub. GitHub Pages trên repo **private** chỉ chạy với tài khoản trả phí (Pro), repo **public** thì miễn phí. Hỏi Vu chọn public hay private trước khi tạo.
- Chọn cách publish: dùng nhánh/thư mục (`/web` qua GitHub Actions, hoặc nhánh `gh-pages`). Vì app là HTML/JS thuần nên không cần bước build.
- Kiểm tra `players.json` được nén khi tải (GitHub Pages tự gzip) và đường dẫn tương đối chạy đúng dưới `/<repo>/`.

Xong khi: mở URL trên điện thoại thật (iPhone Safari) chơi trọn được một Phiên, xoay ngang đúng, bàn phím ảo không che kết quả tìm.
