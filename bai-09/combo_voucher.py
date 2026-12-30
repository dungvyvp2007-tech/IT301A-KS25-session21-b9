"""Gợi ý combo hai dịch vụ dùng hết voucher trên iVIVU: vét cạn để đối chiếu, bảng băm để chạy thật."""


def clean_prices(services):
    """Có sẵn. Trả list giá theo đúng thứ tự của services (mỗi phần tử là bộ (tên, giá))."""
    return [price for name, price in services]


def find_combo_brute(prices, voucher):
    """Vét cạn: trả (i, j) đầu tiên với i < j, hai giá đều lớn hơn 0 và tổng bằng voucher; không có thì None."""
    for i, price in enumerate(prices):
        if price <= 0:
            continue
        for j in range(i + 1, len(prices)):
            if prices[j] > 0 and price + prices[j] == voucher:
                return i, j
    return None


def find_combo_hash(prices, voucher):
    """Duyệt một lượt với từ điển: trả (i, j) với i < j, hai giá đều lớn hơn 0 và tổng bằng voucher; không có thì None."""
    seen = {}
    for j, price in enumerate(prices):
        if price <= 0:
            continue  # Bỏ dịch vụ chưa có giá, giữ nguyên chỉ số ban đầu.
        need = voucher - price
        # Tra trước khi ghi để không ghép dịch vụ với chính nó.
        if need in seen:
            return seen[need], j
        # Chỉ lưu vị trí đầu tiên khi có nhiều dịch vụ cùng giá.
        seen.setdefault(price, j)
    return None


def _format_combo(services, voucher, pair):
    if pair is None:
        return f"Voucher {voucher}: chưa có combo phù hợp"
    i, j = pair
    name1, price1 = services[i]
    name2, price2 = services[j]
    return f"Voucher {voucher}: {name1} + {name2} ({price1} + {price2})"


def suggest(services, voucher):
    """Dòng gợi ý cho một voucher: "Voucher 730: Spa + Tour nửa ngày (480 + 250)" hoặc "Voucher 960: chưa có combo phù hợp"."""
    pair = find_combo_hash(clean_prices(services), voucher)
    return _format_combo(services, voucher, pair)


def suggest_all(services, vouchers):
    """List dòng gợi ý cho từng voucher, thêm một dòng tổng "Có combo: <a>/<b> voucher"."""
    prices = clean_prices(services)
    pairs = {}
    lines = []
    count = 0
    for voucher in vouchers:
        # Các voucher cùng mệnh giá dùng chung kết quả trong lần gọi này.
        if voucher not in pairs:
            pairs[voucher] = find_combo_hash(prices, voucher)
        pair = pairs[voucher]
        if pair is not None:
            count += 1
        lines.append(_format_combo(services, voucher, pair))
    lines.append(f"Có combo: {count}/{len(vouchers)} voucher")
    return lines


if __name__ == "__main__":
    services = [("Đưa đón sân bay", 150), ("Bữa tối", 320), ("Spa", 480), ("Thuê xe máy", 0),
                ("Tour nửa ngày", 250), ("Bữa tối trên du thuyền", 600), ("Massage chân", 410), ("Tour đêm", 250)]
    for line in suggest_all(services, [730, 500, 960, 150, 1080]):
        print(line)
    print(suggest_all([], [500]))
