"""Logic tính chi phí – tách khỏi giao diện để dễ kiểm tra."""
import html
import math
import re

import pandas as pd

STYLES = {"Tiết kiệm": 0.8, "Vừa phải": 1.0, "Thoải mái": 1.4}
STYLE_ORDER = list(STYLES)
ORIGIN_COL = {"Hà Nội": "transport_hn", "TP.HCM": "transport_hcm"}
MODE_COL = {"Hà Nội": "mode_hn", "TP.HCM": "mode_hcm"}


def money(x: float) -> str:
    return f"{x:,.0f}".replace(",", ".")


def trip_len(days: int) -> str:
    """Kiểu 3N2Đ (3 ngày 2 đêm)."""
    return f"{days}N{days - 1}Đ" if days > 1 else "Đi về trong ngày"


def load_cities(path="data/cities.csv") -> pd.DataFrame:
    return pd.read_csv(path)


def cost_parts(row, origin, days, people, style) -> dict:
    """4 hạng mục. Di chuyển lấy đúng giá vé; hệ số phong cách chỉ nhân lưu trú, ăn uống, vui chơi."""
    k = STYLES[style]
    nights = max(days - 1, 0)
    rooms = math.ceil(people / 2)
    return {
        "Di chuyển": row[ORIGIN_COL[origin]] * people,
        "Lưu trú": row["lodging_per_night"] * nights * rooms * k,
        "Ăn uống": row["food_per_day"] * days * people * k,
        "Vui chơi": row["activity_per_day"] * days * people * k,
    }


def trip_total(row, origin, days, people, style) -> float:
    return sum(cost_parts(row, origin, days, people, style).values())


def verdict(diff: float, budget: float) -> str:
    """red: vượt túi · yellow: dư ≤10% · fit: dư 10–30% · green: dư >30%."""
    if diff < 0:
        return "red"
    return "green" if diff > 0.3 * budget else "fit" if diff > 0.1 * budget else "yellow"


def upgrade(row, budget, origin, days, people, style):
    """Mức phong cách cao hơn một bậc nếu vẫn vừa ngân sách, không thì None."""
    i = STYLE_ORDER.index(style)
    if i + 1 < len(STYLE_ORDER) and trip_total(row, origin, days, people, STYLE_ORDER[i + 1]) <= budget:
        return STYLE_ORDER[i + 1]
    return None


def linkify(text: str) -> str:
    """Escape HTML rồi rút gọn mọi URL thành link chữ "Nguồn"."""
    return re.sub(r"\(?(https?://[^\s)]+)\)?", r'<a href="\1" target="_blank">Nguồn</a>', html.escape(text))


def rank(df, budget, origin, days, people, style) -> pd.DataFrame:
    out = df[["city", "region"]].copy()
    out["total"] = [trip_total(r, origin, days, people, style) for _, r in df.iterrows()]
    out["diff"] = budget - out["total"]
    out["verdict"] = [verdict(d, budget) for d in out["diff"]]
    return out.sort_values("total").reset_index(drop=True)


def suggest_fix(df, city, budget, origin, days, people, style):
    """Thử lần lượt: giảm phong cách 1 bậc, bớt 1 ngày, đổi sang điểm rẻ nhất.
    Trả về (thông điệp, thay đổi) của cách đầu tiên vừa túi, hoặc None."""
    row = df[df["city"] == city].iloc[0]
    i = STYLE_ORDER.index(style)
    if i > 0:
        lower = STYLE_ORDER[i - 1]
        total = trip_total(row, origin, days, people, lower)
        if total <= budget:
            return (f"Chỉ cần giảm xuống mức {lower}, chuyến đi sẽ vừa túi và còn dư {money(budget - total)} VNĐ!",
                    {"style": lower})
    if days > 1:
        total = trip_total(row, origin, days - 1, people, style)
        if total <= budget:
            return f"Bớt 1 ngày là xong, tổng chi phí còn {money(total)} VNĐ.", {"days": days - 1}
    cheapest = rank(df, budget, origin, days, people, style).iloc[0]
    if cheapest["city"] != city and cheapest["total"] <= budget:
        return (f"Điểm đến này khó vừa túi. Thử {cheapest['city']}, chỉ tốn {money(cheapest['total'])} VNĐ cho cả nhóm.",
                {"city": cheapest["city"]})
    return None
