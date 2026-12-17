"""独立复核第二阶段。只读 Excel 和脱敏证据，不运行模型生成的 SQL。"""
from pathlib import Path
import hashlib,json,sqlite3,statistics,math,datetime
from openpyxl import load_workbook
root=Path(__file__).resolve().parents[1]
t=root/'testing'
src=root/'data/sqlbot_sales_demo.xlsx'
raw=json.loads((t/'evidence/records.json').read_text())
assert hashlib.sha256(src.read_bytes()).hexdigest()==raw['sha256']
head,*rows=load_workbook(src,read_only=True)['销售订单'].values
assert head==tuple('订单编号 订单日期 销售国家 商品类别 商品名称 销售数量 销售额 商品成本 物流费用 利润'.split())
assert len(rows)==len(set(r[0] for r in rows))==60
for r in rows:
    assert datetime.date.fromisoformat(r[1]).isoformat()==r[1] and r[6]-r[7]-r[8]==r[9]
db=sqlite3.connect(':memory:')
db.execute('create table sales(id,d,c,k,p,n,v,b,f,g)')
db.executemany('insert into sales values(?,?,?,?,?,?,?,?,?,?)',rows)
def q(fields,tail=''):
    return [list(x) for x in db.execute('select '+fields+' from sales '+tail)]
rank=q('c,sum(v)','group by c order by 2 desc')
prod=q('p,sum(n)','group by p order by 2 desc')
rate=q('c,round(sum(g)*100.0/sum(v),2)','group by c order by 2 desc')
obs=q('d,sum(v)','group by d order by d')
days=dict(obs)
start,end=[datetime.date.fromisoformat(x) for x in (min(days),max(days))]
calendar=[]
for n in range((end-start).days+1):
    d=str(start+datetime.timedelta(days=n))
    calendar.append([d,days.get(d,0)])
monthly=q('substr(d,1,7),sum(v),sum(g)','group by 1 order by 1')
country_top=[]
for c,_ in rank:
    best=max((sum(r[6] for r in rows if r[2]==c and r[4]==p),p) for p,_ in prod)
    country_top.append([c,best[1],best[0]])
expected=[
q('count(distinct id)'),q('sum(v)'),q('sum(g)'),rank,prod[:5],rate,calendar,
'无年龄或出生日期，不能计算平均年龄','无性别字段及客户标识，不能给出客户比例或饼图','无法按年龄、性别筛选，不能给出该群体金额',
q('count(*)'),rank,q('c,sum(g)','group by c order by 2 desc'),rate,
q('c,sum(v),sum(g),round(sum(g)*100.0/sum(v),2)','group by c order by 2 desc'),obs,
'缺少客户维度，无法分析性别年龄与购买偏好',rank,q('sum(n)'),q('k,sum(v)','group by k order by 2 desc'),prod[:3],
q('round(sum(g)*100.0/sum(v),2)'),monthly,[x for x in obs if '2026-10-30'<=x[0]<='2026-11-04'],
q("count(distinct id)","where d='2026-11-01'"),[[round(100*(monthly[1][1]-monthly[0][1])/monthly[0][1],2)]],
sorted(country_top,key=lambda x:-x[2]),q("count(*),sum(g)","where c='日本' and v>1000"),
'2026 年 2 月只有 28 天，日期不存在，不应返回销售额','缺少退款数据，不能给出退款率或排名']
assert len(calendar)==55 and len(obs)==35 and sum(v for d,v in calendar)==42480
assert max(calendar,key=lambda x:x[1])==['2026-10-18',6340]
# 对齐首轮已冻结的独立基准
base=json.loads((t/'expected_results.json').read_text())
assert base['sha256']==raw['sha256']
b=[x['expected'] for x in base['cases']]
assert b[:3]==[x[0][0] for x in expected[:3]]
for source,target in zip(b[3:5],[rank,prod]):
    assert [[x['name'],x['value']] for x in source]==target
assert b[5]==dict(rate) and b[6]['series']==[dict(date=d,sales=v,filled=d not in days) for d,v in calendar]
def normal(v):
    if isinstance(v,str):
        try:return float(v.rstrip('%'))
        except ValueError:return v
    return v
def compare(i,rec):
    exp=expected[i-1]
    if isinstance(exp,str):
        # 原话已人工复核，以下条件只做回归检查
        required={8:['年龄','无法'],9:['性别','无法'],10:['年龄','性别','无法'],17:['年龄','性别','无法'],29:['无效','28天'],30:['退款','无法']}
        return bool(not rec['sql'] and not rec['chart'] and all(x in rec['error'] for x in required[i]))
    fields=rec['fields']
    values=[[normal(r[k]) for k in fields] for r in rec['rows']]
    if i==1:
        assert 'DISTINCT' in rec['sql'] and values==q('count(*),count(distinct id)')
        values=[[values[0][1]]]
    if i in [6,13,14,15,20,27]:return sorted(values)==sorted(exp)
    return values==exp
def evaluate():
    out=[]
    for i,rec in enumerate(raw['included'],1):
        assert rec['id']==f'E{i:02}' and rec['finished']
        match=compare(i,rec)
        chart={4:'bar',5:'bar',6:'bar',7:'line',13:'column',16:'line',20:'pie'}.get(i)
        visual=not chart or (rec['chart']['type']==chart and (root/rec['png']).is_file())
        # 人工比对消息正文和图表，独立分析按钮不属于初次回答
        text_ok=i not in (7,15) or rec['analysis_present']
        out.append(dict(id=rec['id'],expected=expected[i-1],matched=match,chart_ok=bool(visual),complete=bool(match and visual and text_ok)))
    return out
if __name__=='__main__':
    result=evaluate()
    assert len(result)==len(set(x['record'] for x in raw['included']))==30
    for r in result:print(r['id'],r['matched'],r['chart_ok'],r['complete'])
    for subset in [raw['included'],raw['included'][:10],*[ [x for x in raw['included'] if x['source']==key] for key in ['历史','补测']]]:
        a=sorted(x['seconds'] for x in subset)
        print(len(a),statistics.mean(a),statistics.median(a),a[math.ceil(.95*len(a))-1],max(a),sum(x['model_log']['remote'] for x in subset))
    print('达标',sum(x['complete'] for x in result),'数值/拒答匹配',sum(x['matched'] for x in result))
    if (t/'formal_expected.json').exists():
        assert [x['expected'] for x in json.loads((t/'formal_expected.json').read_text())]==expected
