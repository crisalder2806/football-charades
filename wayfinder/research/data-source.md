# Nguồn data cầu thủ EPL + La Liga từ 2000/01 (ticket 001)

Ngày làm: 2026-12-12. Mọi con số dưới đây đều lấy từ lần chạy thật (script trong `scripts/`, kết quả trong `samples/`).

## Kết luận ngắn

**Đề xuất: Wikidata làm xương sống + dataset Transfermarkt (dcaribou) làm lớp "đã ra sân thật" cho 2012/13–2025/26.**

- **Wikidata (SPARQL)** là nguồn duy nhất phủ đủ cả hai giải cho **mọi mùa 2000/01 → 2026/27**, có QID sẵn (khỏi phải map), có tên thường gọi (qua tiêu đề bài enwiki), ngày sinh để phân biệt trùng tên, và CC0. Nhược điểm: nó chỉ biết "cầu thủ thuộc CLB X từ năm A đến năm B" (đội hình), không biết ra sân thật; và độ đầy đủ giảm dần ở các mùa gần đây.
- **dcaribou/transfermarkt-datasets** có số phút thi đấu thật nhưng **chỉ từ mùa 2012/13**, **không có 2026/27** (pipeline dừng từ 7/2026) và **không chứa cầu thủ đã giải nghệ trước 2012** (không có Zidane, Henry, Ronaldinho, Raúl). Vì vậy không thể dùng một mình. Nó map sang QID được 100% qua thuộc tính Wikidata `P2446` (Transfermarkt player ID).
- Mùa hiện tại 2026/27: Wikidata + (tuỳ chọn) khối "Current squad" trên bài Wikipedia của CLB.

Không nguồn nào miễn phí, chạy script được, và phủ đủ 2000/01–nay chỉ bằng một mình nó.

## Bảng so sánh

| Nguồn | Phủ EPL+La Liga 2000/01–nay | Ra sân thật hay đội hình | Tên hiển thị / dấu / trùng tên | ID | License / ToS / key | Công sức, chạy lại | Kết luận |
|---|---|---|---|---|---|---|---|
| **Wikidata SPARQL** | Đủ 27 mùa x 2 giải (có item mùa + danh sách CLB). Lỗ: EPL 2025/26 & 2026/27 chưa có danh sách CLB; La Liga 2019/20 đặt nhãn sai ("2018–20"); item "2014–15 Segunda" bị gắn nhầm vào La Liga (đã xử lý) | **Đội hình/membership** (P54 + ngày bắt đầu/kết thúc). Thừa ~35–55% người chưa từng ra sân (trẻ, dự bị, cho mượn) | Tên đủ tốt: nhãn en + tiêu đề enwiki bỏ ngoặc ("Ronaldinho", "Pedri", "Rodri", "Xavi", "Alex"). Dấu giữ nguyên. Có ngày sinh | **QID** (+ P2446 Transfermarkt ID, ~93% có) | CC0, không key. Timeout 60s, 5 query song song, bắt buộc User-Agent | Trung bình: 1 query/mùa/giải, ~40s mỗi cái, hay gặp HTTP 500/trả về cụt nên cần retry + cache. Cả 54 query ≈ 35 phút | **Dùng (chính)** |
| **dcaribou/transfermarkt-datasets** | **Chỉ 2012/13–2025/26** (games từ 2006 nhưng giải VĐQG chỉ từ 2012). Không có 2026/27 (dừng 7/2026). Chỉ chứa cầu thủ đã ra sân trong giai đoạn đó | **Ra sân thật** (từng trận, số phút) | Tên kiểu Transfermarkt: "Pedri", "Rodri", "Vinicius Junior", "Cristiano Ronaldo", dấu giữ. Trùng tên (2 Luis Suárez) tách bằng player_id + ngày sinh | `player_id` Transfermarkt; không có QID nhưng map qua P2446 đạt 497/497 (EPL 2018/19) và 537/539 (La Liga 2013/14) | CC0 (dữ liệu gốc scrape từ Transfermarkt, ToS của họ cấm scrape, vùng xám; dự án cá nhân thì chấp nhận được). Không key | Dễ: tải file `.csv.gz` (appearances 45 MB, players 4 MB, games 5 MB), đọc bằng csv/DuckDB. Chạy lại = tải lại | **Dùng (lớp bổ sung 2012–2025)** |
| ewenme/squads (GitHub) | EPL/La Liga 2004/05–2020/21, đóng băng từ 2020 | Đội hình đăng ký (Transfermarkt) | Tên Transfermarkt, không ID | Không ID, chỉ tên + ngày sinh | Không có license | Dễ nhưng chết | Chỉ dùng để kiểm chứng (đã dùng) |
| FBref | Có lịch sử, nhưng curl bị 403 (Cloudflare); Opta bỏ dữ liệu nâng cao 1/2026 | Ra sân thật | Tên đầy đủ | ID riêng của FBref | ToS cấm spidering, giới hạn ~10 req/phút (theo tài liệu bên thứ ba) | Khó, dễ bị chặn | Bỏ |
| worldfootball.net | curl bị 403 | Có cả hai | Tên đầy đủ | ID riêng | Không rõ, chặn bot | Khó | Bỏ |
| Transfermarkt trực tiếp | Đầy đủ lịch sử, nhưng curl trả 202 rỗng (chặn bot) | Cả hai | Tên thường gọi tốt | ID TM (map QID qua P2446) | ToS cấm scrape | Khó, giòn | Bỏ (dataset ở trên đã là bản scrape sẵn) |
| Kaggle | `davidcariboo/player-scores` chính là dcaribou. Dataset "All Premier League team and players 1992–2026" chỉ EPL, license không ghi, cần đăng nhập/token | – | – | – | Không lấy bằng script được nếu không có token | – | Bỏ |
| football-data.org (free) | 12 giải gồm EPL + La Liga, 10 req/phút, cần key. **Gói free không có squads/lineups** (từ €29/tháng); độ sâu lịch sử không ghi | Chỉ tỉ số, lịch, BXH | – | ID riêng | Cần key, không rõ quyền phân phối lại | – | Bỏ |
| API-Football (free) | 100 req/ngày, cần key. Giới hạn mùa của gói free **chưa xác minh được** (tôi không có key để thử) | – | – | ID riêng | Cần key, không phát hành lại dữ liệu | – | Bỏ (rủi ro, không đủ lịch sử) |
| openfootball | Public domain, nhưng **chỉ có kết quả trận**, không có cầu thủ/đội hình | Không có cầu thủ | – | – | CC0 | – | Vô dụng cho bài toán này |
| Wikipedia (bài CLB, mục "Current squad") | Chỉ mùa hiện tại. Danh sách theo mùa trong quá khứ không chuẩn hoá | Đội hình hiện tại (cả trẻ, cho mượn) | Link bài → QID qua `pageprops` | QID | CC BY-SA, API bị 429 nếu gọi dồn | Thử: 40 CLB, 1.588 dòng, 177 dòng không có link (11%) | **Tuỳ chọn cho 2026/27** |
| ESPN / pulselive (API không chính thức) | ESPN trả 200 cho danh sách đội; pulselive trả 400 khi gọi trần. Không đánh giá sâu | – | – | ID riêng | Không chính thức, có thể đổi/chặn bất cứ lúc nào | – | Không thử đủ, bỏ |

## Phương án đề xuất chi tiết

1. **Xương sống Wikidata.** Với mỗi (giải, mùa): lấy danh sách CLB tham dự (`P1923` trên item mùa), rồi lấy cầu thủ có `P54` (member of sports team) tại các CLB đó với ngày bắt đầu/kết thúc chồng lên mùa. Mỗi cầu thủ lấy luôn: QID, nhãn, tiêu đề enwiki, ngày sinh (P569), Transfermarkt ID (P2446), số sitelinks. Các statement thiếu ngày bắt đầu bị bỏ (strict), vì nếu không thì mỗi mùa có ~3.700 người (Barcelona 713 người) do thiếu ngày.
2. **Quy tắc suy mùa từ ngày (`WD_RULE=summer_sy`, mặc định trong `wdseason.py`).** Ngày chỉ có độ chính xác "năm" được coi là chuyển nhượng mùa hè: ở CLB từ năm Ys đến năm Ye thì phủ các mùa Ys…Ye-1; stint có Ys = Ye (cho mượn ngắn) phủ mùa kết thúc năm đó. Đã so 3 biến thể (`samples/rule_comparison.txt`); biến thể này cân bằng nhất (ít người thừa hơn "lenient", recall tương đương).
3. **Lớp Transfermarkt cho 2012/13–2025/26.** Cầu thủ-mùa có mặt nếu (có phút thi đấu >0 trong TM) HOẶC (Wikidata strict). Có số phút thì đánh dấu "đã ra sân thật" và loại bớt dự bị/trẻ chưa từng đá. Ghép bằng P2446.
4. **Mùa hiện tại 2026/27.** Wikidata (danh sách CLB phải khai tay, xem rủi ro) + tuỳ chọn gộp thêm `scripts/wiki_current_squads.py`. Nếu dcaribou hoạt động lại thì dùng luôn.
5. **Tên hiển thị:** ưu tiên tiêu đề enwiki bỏ phần ngoặc (WP:COMMONNAME: "Alex", "Xavi", "Saúl", "Gabi", "Diego"), rồi nhãn en, cho phép file override tay (ví dụ Raúl: tiêu đề bài là "Raúl González", nhãn là "Raúl"). Khi 2 người trùng tên hiển thị (138/9.453 ≈ 1,5%) thì hiển thị thêm năm sinh hoặc CLB; khoá nội bộ luôn là QID.

## Mẫu đã kéo thử

Chạy thật toàn bộ 2 giải x 27 mùa (2000/01–2026/27), gộp Transfermarkt cho 2012–2025.

- `samples/snapshot_full.json` (4,1 MB, định dạng đầy đủ): **9.619 cầu thủ**, 46.784 dòng cầu thủ-mùa.
- `samples/sample_players.json`: 48 cầu thủ (Ronaldinho, Zidane, Henry, Messi, Pedri, Yamal, Haaland, Saka, 3 Rodri, 2 Luis Suárez, Alex, ... + 8 người ngẫu nhiên từ 2000/01 + 8 người ngẫu nhiên từ 2026/27). Ví dụ: Ronaldinho `Q39444` Barcelona 2003/04–2008/09; Pedri `Q66606355` Barcelona 2020/21–2026/27 kèm số phút (2.428 phút năm 2020/21).
- `samples/season_counts.csv`: số cầu thủ mỗi mùa. Rút gọn:

| Mùa | EPL (Wikidata) | EPL sitelinks>=10 | La Liga (Wikidata) | La Liga sitelinks>=10 |
|---|---|---|---|---|
| 2000/01 | 901 | 463 | 605 | 426 |
| 2005/06 | 902 | 615 | 720 | 565 |
| 2010/11 | 1.002 | 766 | 777 | 645 |
| 2015/16 | 1.008 | 769 | 802 | 634 |
| 2020/21 | 982 | 757 | 798 | 603 |
| 2025/26 | 995 | 735 | 742 | 594 |
| 2026/27 | 962 | 691 | 671 | 532 |

Trong thực tế mỗi giải mỗi mùa có ~500–600 người ra sân thật (TM), nên Wikidata thừa nhiều (đội hình đăng ký + trẻ); lọc theo chỉ số nổi tiếng sẽ cắt phần thừa này.

- **Độ phủ so với Transfermarkt (cầu thủ ra sân thật), `samples/recall_vs_transfermarkt.txt`:**

| Mùa | EPL: tìm thấy / cầu thủ chủ lực (>=900 phút) | La Liga: tìm thấy / chủ lực |
|---|---|---|
| 2012/13 | 96% / 98% | 96% / 99% |
| 2015/16 | 93% / 96% | 93% / 97% |
| 2018/19 | 83% / 87% | 74% / 82% |
| 2021/22 | 82% / 86% | 73% / 75% |
| 2023/24 | 69% / 77% | 60% / 69% |
| 2025/26 | 64% / 73% | 57% / 68% |

  Tức là Wikidata đủ tốt cho giai đoạn cũ nhưng thiếu ~25–30% cầu thủ chủ lực ở các mùa gần đây (người dùng Wikidata chưa điền ngày). Đây là lý do cần lớp Transfermarkt cho 2012–2025.
- **Kiểm chứng giai đoạn không có TM (2008/09)** so với đội hình đăng ký Transfermarkt (ewenme/squads): Wikidata tìm thấy 92% (EPL) và 82% (La Liga) tên trong đội hình đăng ký; phần thiếu chủ yếu là cầu thủ trẻ/mờ (ví dụ Mineiro, Chris Herd; ở lần chạy đầu còn thiếu vài tên tuổi như Gudjohnsen, Robinho, do thiếu statement hoặc đã rời CLB giữa mùa). Kiểm tra tay các ngôi sao 2003/04 (Ronaldinho, Zidane, Raúl, Figo, Henry, Beckham, Rooney, Lampard, Gerrard, van Nistelrooy): tất cả đều có và đúng CLB/năm.
- **Mùa 2026/27 từ Wikipedia** (`samples/current_squads_2026-27.json`): 40 CLB, 1.588 cầu thủ, 177 (11%) không có link bài nên không có QID. Số cầu thủ mỗi CLB dao động 22–68 (Everton 22, Hull 68) vì bao gồm cả trẻ/cho mượn.
- **Dung lượng JSON (ước tính từ chính snapshot, chỉ giữ id, tên, ngày sinh, tmId, danh sách [giải, mùa]):**
  - Toàn bộ 9.619 người: ~1,2 MB, **~230 KB gzip**.
  - Chỉ người có sitelinks>=10 (6.538 người): ~0,9 MB, **~165 KB gzip**.
  - Thêm Serie A, Bundesliga, Ligue 1: nhân khoảng 2,5–3 lần, vẫn dưới 1 MB gzip. Mã hoá mùa dạng bitmask hoặc chuỗi nén sẽ giảm thêm khoảng một nửa.

## Rủi ro và lỗ hổng đã biết

1. **Wikidata là đội hình, không phải ra sân.** Có người bị tính là thuộc giải vì học viện của CLB (ví dụ Kepa ở Athletic từ 2004 khi chưa ra sân đội một). Chỉ khắc phục được cho 2012–2025 bằng phút TM. Với 2000–2011 phải dựa vào bộ lọc nổi tiếng.
2. **Ngày chỉ có độ chính xác năm** làm lệch ±1 mùa ở đầu/cuối thời gian ở CLB (cầu thủ chuyển giữa mùa). Chấp nhận được vì game không cần chính xác theo mùa.
3. **Độ phủ giảm ở mùa gần đây** (xem bảng). Với 2026/27 chưa đo được vì không có "sự thật" để so; dự kiến thấp hơn 2025/26. Gộp thêm khối squad Wikipedia là giải pháp. Nới lỏng quy tắc (cho cả statement không có ngày) chỉ tăng thêm ~6 điểm recall mà tăng nhiễu gấp 3, nên không dùng.
4. **Danh sách CLB mùa hiện tại phải khai tay.** Item "2025–26 Premier League" và "2026–27 Premier League" chưa có danh sách tham dự. `build_snapshot.py` ghép từ các mùa lân cận + thuộc tính `P118` của CLB; Chelsea thiếu `P118` trên Wikidata nên phải thêm tay. Cần rà lại danh sách 20 CLB mỗi mùa hè. Serie A cũng thiếu danh sách ở 2004/05 và 2023/24–2026/27 (Bundesliga và Ligue 1 đủ 27 mùa) nên khi mở rộng sẽ gặp lại vấn đề này.
5. **Độ ổn định của Wikidata Query Service:** timeout 60s, ngưỡng "60 giây xử lý mỗi 60 giây", 5 query song song; thực tế gặp HTTP 500, phản hồi bị cắt và ký tự điều khiển trong JSON (đã xử lý: `strict=False`, retry với backoff, cache từng mùa). Chạy tuần tự, không song song.
6. **Tên:** 39 người (0,4%) không có nhãn en lẫn bài enwiki (tên hiển thị thành QID) nên cần loại hoặc dùng nhãn ngôn ngữ khác; tiêu đề bài đôi khi là tên đầy đủ chứ không phải tên thường gọi (Raúl González) nên cần file override.
7. **dcaribou đang tạm dừng** (số liệu đến 6/7/2026), chỉ ảnh hưởng 2026/27; dữ liệu cũ vẫn tải được. Giấy phép CC0 nhưng nguồn gốc là scrape Transfermarkt; nên tải về một lần, lưu bản sao cố định, dự án cá nhân/không thương mại.
8. 657 trên 9.619 người (7%) không có Transfermarkt ID nên không có số phút.
9. Wikipedia API trả 429 nếu gọi dồn; cần ngủ vài giây giữa các request.

## Gợi ý cho ticket script (005)

- Giữ cache thô theo mùa (đã làm: `build_snapshot.py` lưu "stints" rồi mới áp quy tắc, đổi quy tắc không cần query lại).
- Thứ tự: (1) Wikidata per season, (2) tải TM `games/appearances` + ghép P2446, (3) tuỳ chọn Wikipedia current squad, (4) áp bộ lọc nổi tiếng từ ticket 002 (sitelinks đã có sẵn trong snapshot) rồi xuất JSON gọn.
- Thêm giải mới = thêm QID giải vào `LEAGUES` + kiểm tra mùa nào thiếu danh sách CLB.

## Cách chạy lại

```
# 1) tải TM (thư mục mới, rỗng)
mkdir raw-tm && cd raw-tm
B=https://pub-e682421888d945d684bcae8890b0ec20.r2.dev/data
for f in players appearances games clubs competitions; do curl -sfLO $B/$f.csv.gz; done
# 2) build (cache theo mùa, chạy lại tiếp tục từ chỗ dừng)
python3 -I scripts/build_snapshot.py <raw-tm> <cache-dir> samples
# 3) thống kê / mẫu / current squad
python3 -I scripts/recall_by_season.py <raw-tm> samples/snapshot_full.json
python3 -I scripts/make_sample.py samples/snapshot_full.json samples/sample_players.json
python3 -I scripts/wiki_current_squads.py samples/current_squads_2026-27.json <QID các CLB>
```

Các file TM tải về (52 MB) không để trong repo; tải lại theo lệnh trên. Các script khác: `tm_coverage.py` (số trận/cầu thủ theo mùa của TM), `wd_vs_tm.py`, `wd_vs_ewenme.py` (đo recall), `wd_relaxed_probe.py` (thử quy tắc nới lỏng).

## Nguồn

- dcaribou/transfermarkt-datasets: https://github.com/dcaribou/transfermarkt-datasets (README ghi cập nhật tạm dừng, CC0)
- Wikidata Query Service giới hạn: https://www.mediawiki.org/wiki/Wikidata_Query_Service/User_Manual
- Wikidata license CC0: https://www.wikidata.org/wiki/Wikidata:Licensing
- ewenme/squads: https://github.com/ewenme/squads
- football-data.org: https://www.football-data.org/pricing và https://www.football-data.org/coverage
- API-Football: https://www.api-football.com/pricing (trang trả 403 khi tải, dùng kết quả tìm kiếm)
- openfootball/england: https://github.com/openfootball/england
- FBref / Sports Reference data use: https://www.sports-reference.com/data_use.html ; tin Opta rút dữ liệu: https://awfulannouncing.com/soccer/sports-reference-pulls-advanced-data-agreement-violation-dispute.html
- Kaggle player-scores (dcaribou): https://www.kaggle.com/datasets/davidcariboo/player-scores
