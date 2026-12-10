"""Chạy: python test_core.py"""
import pandas as pd

from core import linkify, rank, suggest_fix, trip_len, trip_total, upgrade, verdict

df = pd.DataFrame([
    {"city": "A", "region": "X", "transport_hn": 1_000_000, "transport_hcm": 2_000_000,
     "lodging_per_night": 500_000, "food_per_day": 200_000, "activity_per_day": 100_000},
    {"city": "B", "region": "X", "transport_hn": 200_000, "transport_hcm": 200_000,
     "lodging_per_night": 100_000, "food_per_day": 100_000, "activity_per_day": 0},
])
a = df.iloc[0]

# 3 người, 3 ngày: đi lại 3tr (không nhân hệ số) + (500k×2 đêm×2 phòng + 200k×3×3 + 100k×3×3) × hệ số
assert trip_total(a, "Hà Nội", 3, 3, "Vừa phải") == 7_700_000
assert trip_total(a, "Hà Nội", 3, 3, "Tiết kiệm") == 3_000_000 + 4_700_000 * 0.8  # 6.76tr
assert trip_total(a, "Hà Nội", 1, 1, "Vừa phải") == 1_300_000  # 1 ngày = 0 đêm

assert verdict(-1, 100) == "red" and verdict(10, 100) == "yellow"
assert verdict(11, 100) == "fit" and verdict(31, 100) == "green"
assert list(rank(df, 1e7, "Hà Nội", 3, 3, "Vừa phải")["city"]) == ["B", "A"]

# Thoải mái = 3tr + 4.7tr×1.4 = 9.58tr
assert upgrade(a, 9_600_000, "Hà Nội", 3, 3, "Vừa phải") == "Thoải mái"
assert upgrade(a, 9_000_000, "Hà Nội", 3, 3, "Vừa phải") is None
assert upgrade(a, 1e9, "Hà Nội", 3, 3, "Thoải mái") is None

# Vừa phải 7.7tr, Tiết kiệm 6.76tr -> ngân sách 7tr thì gợi ý giảm phong cách
assert suggest_fix(df, "A", 7_000_000, "Hà Nội", 3, 3, "Vừa phải")[1] == {"style": "Tiết kiệm"}
# đã Tiết kiệm, bớt 1 ngày: 3tr + (1tr+1.2tr+0.6tr)×0.8 = 5.24tr
assert suggest_fix(df, "A", 5_500_000, "Hà Nội", 3, 3, "Tiết kiệm")[1] == {"days": 2}
assert suggest_fix(df, "A", 2_000_000, "Hà Nội", 3, 3, "Tiết kiệm")[1] == {"city": "B"}
assert suggest_fix(df, "A", 10, "Hà Nội", 3, 3, "Tiết kiệm") is None
assert trip_len(3) == "3N2Đ" and trip_len(1) == "Đi về trong ngày"
assert linkify("Vexere (https://vexere.com) xe <b>") ==     'Vexere <a href="https://vexere.com" target="_blank">Nguồn</a> xe &lt;b&gt;'
print("OK")
