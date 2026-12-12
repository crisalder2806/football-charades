# football-charades

Charade cầu thủ bóng đá: một người cầm máy, xem tên cầu thủ, diễn cho cả nhóm đoán. Data gồm Premier League và La Liga từ mùa 2000/01.

- `web/`: game (HTML/JS thuần, không build). Deploy lên GitHub Pages khi push vào `main`.
- `pipeline/`: script tạo `web/data/players.json` từ Wikidata, Transfermarkt và lượt xem Wikipedia. Xem `pipeline/README.md`.
- `wayfinder/`: map kế hoạch và các ticket quyết định.

Chạy local:

```bash
python3 -m http.server 8781 --directory web
```
