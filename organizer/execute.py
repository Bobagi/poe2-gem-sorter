import json, sys, time
import layout as L
from lib import *
focus_once()
items={i['id']:i for i in L.items}
phase=sys.argv[1]; limit=int(sys.argv[2]) if len(sys.argv)>2 else 10**9
tabs=(4,) if phase=='gems' else (1,2,3)
log=open(f'moves_{phase}.log','a')
cur_tab=[None]
def tab(t):
    if cur_tab[0]!=t: goto_tab(t); cur_tab[0]=t
def rect_center(r,c,h,w,j):
    return X0+(c+w/2)*P+random.uniform(-j,j)*P, Y0+(r+h/2)*P+random.uniform(-j,j)*P
def clk(t,r,c,h,w):
    tab(t)
    j=0.12 if h*w==1 else 0.05
    x,y=rect_center(r,c,h,w,j)
    assert X0+2<x<X0+12*P-2 and Y0+2<y<Y0+12*P-2, 'click outside grid'
    mv(x,y); time.sleep(random.uniform(0.05,0.09)); focus()
    pyautogui.click(); time.sleep(random.uniform(0.16,0.24))
occ={}
def cells(t,r,c,h,w): return {(t,r+a,c+b) for a in range(h) for b in range(w)}
for i in items.values(): 
    for x in cells(i['tab'],i['r'],i['c'],i['h'],i['w']): occ[x]=i['id']
nmoves=[0]
def verify():
    t=cur_tab[0]; park(); prev=None
    for _ in range(10):
        cur=occupied_set()
        if cur==prev: break
        prev=cur; time.sleep(0.3)
    want={(r,c) for (tt,r,c) in occ if tt==t}
    if cur!=want:
        raise Abort(f'screen mismatch on tab {t}: missing {sorted(want-cur)[:4]} extra {sorted(cur-want)[:4]}')
def move(i,t,r,c):
    if nmoves[0]>=limit: raise SystemExit('limit')
    clk(i['tab'],i['r'],i['c'],i['h'],i['w'])
    for x in cells(i['tab'],i['r'],i['c'],i['h'],i['w']): occ.pop(x,None)
    clk(t,r,c,i['h'],i['w'])
    i['tab'],i['r'],i['c']=t,r,c
    for x in cells(t,r,c,i['h'],i['w']): occ[x]=i['id']
    verify()
    nmoves[0]+=1; log.write(f"{i['name']} -> {t},{r},{c}\n"); log.flush()
# merges (only in rest phase): same name, partial stacks, combined <= max
if phase=='rest':
    for t in tabs: tab(t); verify()
    groups={}
    for i in items.values():
        if i['stack'] and i['tab'] in tabs: groups.setdefault(i['name'],[]).append(i)
    for n,g in groups.items():
        part=[i for i in g if i['stack'][0]<i['stack'][1]]
        while len(part)>=2:
            a,b=part[0],part[1]
            if a['stack'][0]+b['stack'][0]>a['stack'][1]: break
            clk(b['tab'],b['r'],b['c'],1,1); clk(a['tab'],a['r'],a['c'],1,1)
            for x in cells(b['tab'],b['r'],b['c'],1,1): occ.pop(x,None)
            a['stack']=(a['stack'][0]+b['stack'][0],a['stack'][1]); del items[b['id']]; part.pop(1)
            verify(); log.write(f"merge {n}\n"); print('merged',n)
L.items=list(items.values())
T=L.place_all()
pending=[i for i in items.values() if L.key(i)[0] in tabs and (i['tab'],i['r'],i['c'])!=tuple(T[i['id']])]
print('to move',len(pending))
def target_cells(i): t=T[i['id']]; return cells(t[0],t[1],t[2],i['h'],i['w'])
def free(cs,me): return all(occ.get(x) in (None,me) for x in cs)
while pending:
    prog=False
    pending.sort(key=lambda i:(i['tab']!=cur_tab[0],i['tab'],T[i['id']][0]))
    for i in list(pending):
        if free(target_cells(i),i['id']):
            move(i,*T[i['id']]); pending.remove(i); prog=True; break
    if prog: continue
    i=pending[0]; reserved=set().union(*[target_cells(p) for p in pending])
    b=items[next(occ[x] for x in target_cells(i) if occ.get(x) not in (None,i['id']))]
    spot=None
    for t in [b['tab']]+[x for x in tabs if x!=b['tab']]:
        for r in range(12):
            for c in range(12):
                cs=cells(t,r,c,b['h'],b['w'])
                if all(x[1]<12 and x[2]<12 for x in cs) and free(cs,b['id']) and not cs&reserved: spot=(t,r,c); break
            if spot: break
        if spot: break
    assert spot, 'no temp spot'
    move(b,*spot)
    if b not in pending: pending.append(b)
park(); print('done moves',nmoves[0])

for t in tabs: tab(t); verify()
print('final check ok')
