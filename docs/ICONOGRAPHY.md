# Iconography · COBODI 004D V2

13 nhóm trình bày. Màu là đề xuất. Tỷ lệ so nét với Ice tính theo relative luminance sRGB. Không dùng màu riêng để truyền đạt loại hình.

|VI|EN|Group|Fill|Stroke|Contrast|
|---|---|---|---|---|---|
|Chạy|Running|road|#FFBD56|#85410A|6.96:1|
|Trail|Trail Running|trail|#85D6A4|#206346|6.54:1|
|Bơi|Swimming|swim|#79C9FD|#145C98|6.36:1|
|Sức mạnh|Strength / Core|strength|#C49AFB|#613098|8.05:1|
|Phục hồi|Recovery|recovery|#A1CAFB|#385F9D|5.83:1|
|Thi đấu|Race|race|#FFD35C|#815213|6.09:1|
|Đạp xe|Cycling / Ride|cycling|#FF9B85|#983F32|6.20:1|
|Đi bộ|Walking|walking|#7DD9E5|#09677D|5.91:1|
|Workout|General Workout|cardio|#FF93B2|#9C2859|6.70:1|
|Yoga|Yoga / Mobility|yoga|#D6BCFF|#674493|6.79:1|
|Khác|Other|other|#B9C8D6|#415971|6.63:1|
|Hiking|Hiking|hiking|#98CD8D|#375B29|7.13:1|
|Trekking|Trekking|trekking|#EBA976|#784117|7.47:1|

Hình gốc gồm đôi giày có dây và đế, hai đồi, sóng, tạ, trăng và Z, cúp, xe đạp, dấu chân, biển chỉ đường, ba lô, tia năng lượng, tư thế yoga và người chuyển động. Không dùng emoji, backpack, ví, đồng hồ cho Workout hoặc ECG cho Khác. SVG viewBox 48, đệm quang học khoảng 2–5, nét bo tròn 2.6 và 3.1 cho cỡ dưới 25. Kiểm tra 21 px lịch, 28 px tổng quan, 36 px danh sách và 48 px thẻ nổi bật. Canvas dùng cùng path và màu qua paint. Nhãn đi cùng icon, aria-hidden khi đã có chữ.

[Registry](../backend/registry.py) giữ mã COROS 100, 102, 300, 402 đã quan sát. Không gán mã khác từ bảng workout. FIT/CSV ánh xạ theo tên rõ ràng, giữ nguyên tên nguồn. Walking, Hiking, Trekking giữ ba loại phân tích và ba icon riêng. Hiking dùng biển chỉ đường, Trekking dùng ba lô, cả hai được duyệt. Core dùng strength, bike/ride/cycling dùng cycling. Race là thuộc tính sự kiện, recovery chỉ dùng khi có bằng chứng. Workout Type không làm thay icon. Mã lạ giữ code, fallback Khác. Chưa có tên gốc trong các revision COROS cũ, trường provider_name trả null. Không dựng tên hoặc mục đích từ pace. Mọi bản sao taxonomy TypeScript phải khớp API qua test_registry_parity.

[Asset dùng lại](../web/app/activity-icons.tsx) và [quy chuẩn](BRAND_GUIDELINES.md).