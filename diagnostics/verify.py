from pathlib import Path
from statistics import mean
from collections import defaultdict
import csv, json
base=Path(__file__).resolve().parent
def rows(f):return list(csv.DictReader((base/f).open(encoding='utf-8-sig')))
def take(rs,**kw):return [x for x in rs if all(x[k]==v for k,v in kw.items())]
def one(rs,**kw):
    r=take(rs,**kw)
    assert len(r)==1,kw
    return r[0]
def pair(items):return tuple(round(mean(float(x[k]) for x in items),2) for k in ('FAA','AF'))
def score(items,**kw):
    rs=take(items,**kw)
    assert len(rs)==5 and len(set(x['seed'] for x in rs))==5
    return tuple(mean(float(x[k]) for x in rs) for k in ('FAA','AF'))
a=rows('original.csv'); native=take(a,path='native',mode='fusion')
pooled=take(a,path='pooled',mode='fusion')
fixed=take(rows('fixed_batches.csv'),mode='fusion')
ds=['smallnorb','openloris','core50','eth80']
assert len(native)==len(pooled)==len(fixed)==60
for source in [native,pooled,fixed]:
    assert len({(r['arm'],r['dataset'],r['seed']) for r in source})==60
    for arm in ('margin','permuted','half'):
        for d in ds:score(source,arm=arm,dataset=d)
assert pair(take(native,arm='margin'))==(76.38,2.75)
for src,gain,drop in [(native,1.84,.68),(pooled,-.70,-.34)]:
    t=take(src,arm='margin');v=take(src,arm='permuted')
    assert round(mean(float(x['FAA']) for x in t)-mean(float(x['FAA']) for x in v),2)==gain
    assert round(mean(float(x['AF']) for x in v)-mean(float(x['AF']) for x in t),2)==drop
for d,leader in zip(ds,('half','margin','margin','permuted')):
    m={k:score(fixed,arm=k,dataset=d) for k in ('margin','permuted','half')}
    assert max(m,key=lambda k:m[k][0])==min(m,key=lambda k:m[k][1])==leader
bs=rows('boundary_loss.csv')
assert len(bs)==285 and len({(b['dataset'],b['seed'],b['fold'],b['boundary']) for b in bs})==285
assert sum(float(b['reassigned_ce'])>float(b['original_ce'])+1e-12 for b in bs)==284
def avgmetric(items,k,group=('dataset','seed','fold')):
    if not group:return mean(float(x[k]) for x in items)
    by=defaultdict(list)
    for x in items:by[x[group[0]]].append(x)
    return mean(avgmetric(g,k,group[1:]) for g in by.values())
assert [round(avgmetric(bs,k),3) for k in ('original_ce','reassigned_ce')]==[1.111,1.144]
g=one(rows('geometry.csv'),arm='permuted',dataset='pooled')
assert [int(g[k]) for k in ('eligible','step_changed','above_limit')]==[749405,190270,95086]
p=rows('policy.csv')
for arm,fields,expected in [('independent',['active_head_batches','eligible_head_batches','admitted','boundaries'],[13024,17775,265,285])]:
    r=one(p,arm=arm,dataset='pooled')
    assert [int(r[k]) for k in fields]==expected
t=rows('../tables/table1/main_table_five_seed.csv')
assert len(t)==52
assert pair(take(t,method='CRAFT'))==(76.38,2.75)
assert pair(take(t,method='MIR'))==(66.90,6.20)
for d in ds:
    g=one(t,method='CRAFT',dataset=d)
    others=[c for c in take(t,dataset=d) if c['method'] not in ['CRAFT','Joint']]
    assert all(float(x['FAA'])<float(g['FAA']) and float(x['AF'])>float(g['AF']) for x in others)
print('Passed: paired performance, step rankings, fixed prototype losses, taskwise selection, gate, main comparison.')

capacity = rows('capacity.csv')
assert len(capacity) == 36
assert len({(r['dataset'],r['capacity'],r['ratio']) for r in capacity}) == 36
for size, expected in [('500', (69.36, 8.20)), ('5000', (76.04, 3.07))]:
    group = take(capacity,capacity=size,ratio='1.0')
    assert len(group) == 4
    assert tuple(round(mean(float(r[k]) for r in group),2) for k in ('FAA_mean','AF_mean')) == expected
print('Verified the matched-target capacity comparison (three seeds).')
