"""只读评分。默认复核冻结样本，也可传入新旧版六题 JSON 的路径。"""
import argparse
import json, hashlib, statistics, datetime
from pathlib import Path
import openpyxl

root = Path(__file__).resolve().parents[1]
def read(name):
    return json.loads((root/name).read_text())
src = root/'data/sqlbot_sales_demo.xlsx'
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("file", nargs="?", type=Path, default=root/"business-value/trial.json",
                    help="可选，实验导出的 JSON 路径。支持相对毫秒或旧版 ISO 时间。")
args = parser.parse_args()
try:
    record = json.loads(args.file.expanduser().read_text(encoding="utf-8-sig"))
except (OSError, ValueError):
    parser.error("无法读取记录，请核对文件路径和 JSON 格式。")
if not isinstance(record,dict) or record.get('version') != 1 or record.get('hash') != hashlib.sha256(src.read_bytes()).hexdigest():
    parser.error("记录版本或模拟数据摘要不匹配。")

book = openpyxl.load_workbook(src, read_only=True, data_only=True)
headers,*rows = book['销售订单'].values
assert list(headers)==list(read('deployment/S1-002.json')['结构'])
assert len(rows)==len({r[0] for r in rows})==60
jp = [r for r in rows if r[2]=='日本' and r[6]>1000]
expected = {'E19':[sum(r[5] for r in rows)],
            'E25':[len({r[0] for r in rows if r[1]=='2026-11-01'})],
            'E28':[len(jp),sum(r[9] for r in jp)]}
hist = {r['id']:r for r in read('testing/evidence/records.json')['included']}
log = record.get("log")
plan = [("manual", i) for i in expected] + [("replay", i) for i in ("E25", "E28", "E19")]
if not isinstance(log, list) or len(log) != len(plan) or any(
        not isinstance(x,dict) or (x.get("mode"),x.get("id")) != task
        for x,task in zip(log,plan)):
    parser.error("记录须包含两轮共六次按协议排序的作答。")
if all("offset_ms" in x and "at" not in x for x in log):
    times = [x["offset_ms"] for x in log]
elif all("at" in x and "offset_ms" not in x for x in log):
    try:
        stamps = [datetime.datetime.fromisoformat(x["at"].replace("Z","+00:00")) for x in log]
        if any(t.tzinfo is None for t in stamps):
            raise ValueError
        times = [round((t-stamps[0]).total_seconds()*1000) for t in stamps]
    except (AttributeError, TypeError, ValueError, OverflowError):
        parser.error("旧记录需带时区的 ISO 时间。")
else:
    parser.error("请统一使用 offset_ms 或旧版 at，不能混用。")
if times[0] != 0 or any(type(t) is not int or t < 0 for t in times):
    parser.error("题目起始时间须为从 0 开始的非负毫秒。")
for i,x in enumerate(log):
    ms = x.get("ms")
    # 分别取整起始时间与时长可能产生 1 毫秒误差。
    if type(ms) is not int or ms <= 0 or (i and times[i] < times[i-1]+log[i-1]["ms"]-1):
        parser.error("计时无效或存在重叠。")
    events = x.get("actions")
    if not isinstance(events,list):
        parser.error("缺少操作列表。")
    last = 0
    for event in events:
        if not (isinstance(event,list) and len(event)==3 and event[0] in ("sum","country","date","min")
                and type(event[1]) is int and 0<=event[1]<=len(rows)
                and type(event[2]) is int and last<=event[2]<=ms):
            parser.error("操作记录格式或时间范围无效。")
        last = event[2]
    ans = x.get("answer")
    if "answer" not in x or (ans is not None and not (
            isinstance(ans,list) and len(ans)==len(expected[x["id"]]) and all(type(v) is int for v in ans))):
        parser.error("作答字段或答案数量无效。")
pairs=[]
for key,truth in expected.items():
    r=hist[key]
    assert list(r['rows'][0].values())==truth
    a,b=[x for x in log if x['id']==key]
    pairs.append(dict(id=key,record=r['record'],expected=truth,manual=a['answer'],replay=b['answer'],
        manual_ms=a['ms'],replay_ms=b['ms'],delta_ms=a['ms']-b['ms'],
        manual_correct=a['answer']==truth,replay_correct=b['answer']==truth,
        historical_seconds=r['seconds'],operations=r['model_log']['deepseek']))
def total(field):
    return sum(x[field] for x in pairs)
m,b=total('manual_ms')/1000,total('replay_ms')/1000
s=round(total('historical_seconds'),3)
print(json.dumps(dict(pairs=pairs,manual_seconds=m,replay_seconds=b,
    manual_correct=total('manual_correct'),replay_correct=total('replay_correct'),
    median_paired_delta_seconds=statistics.median(r['delta_ms'] for r in pairs)/1000,
    historical_seconds=s,operations=total('operations'),
    scenario_only=dict(hourly_CNY=30,manual=round(m/120,4),replay=round(b/120,4),
        serial_seconds=round(b+s,3),api_break_even_CNY=round((m-b-s)/120,4))),ensure_ascii=False,indent=2))
