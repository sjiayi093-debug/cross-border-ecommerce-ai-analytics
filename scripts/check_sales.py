"""只读核算销售订单，Markdown 输出到终端。"""
from pathlib import Path
from decimal import Decimal
import hashlib
import openpyxl

source = Path(__file__).resolve().parents[1] / "data/sqlbot_sales_demo.xlsx"
book = openpyxl.load_workbook(source, read_only=True, data_only=True)
headers, *rows = book["销售订单"].values
assert headers == tuple("订单编号 订单日期 销售国家 商品类别 商品名称 销售数量 销售额 商品成本 物流费用 利润".split())
rows = [r for r in rows if any(v is not None for v in r)]
assert all(v not in (None, "") for r in rows for v in r)
dates = [r[1] for r in rows]
def totals(group):
    return [len(group)] + [sum(Decimal(str(r[i])) for r in group) for i in (6,9,5)]
total = totals(rows)
groups = {c: totals([r for r in rows if r[2] == c]) for c in sorted({r[2] for r in rows})}
assert [sum(col) for col in zip(*groups.values())] == total
errors = sum(r[6]-r[7]-r[8] != r[9] for r in rows)
print("# 首轮标准答案 · 销售订单\n")
print("来源为 data/sqlbot_sales_demo.xlsx，SHA-256 为", hashlib.sha256(source.read_bytes()).hexdigest())
print("\n字段依次为", "、".join(headers))
print(f"\n日期从 {min(dates)} 到 {max(dates)}。非空数据 {len(rows)} 行，订单编号去重后 {len(set(r[0] for r in rows))} 个，无空字段。")
print("\n全表无筛选，逐列求和。销售额按行直接加总，不再乘数量。销量取销售数量。金额沿用原值，币种待确认。")
print("\n|销售国家|记录数|销售额|利润|销量|\n|---|---:|---:|---:|---:|")
for country, values in sorted(groups.items(), key=lambda x:-x[1][1])+[("合计",total)]:
    print("|"+"|".join(map(str,[country]+values))+"|")
print(f"\n分国汇总与全表一致。按销售额减商品成本再减物流费用复算，与利润列不一致的有 {errors} 行。标准答案取利润列。")

