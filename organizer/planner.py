import json, re
import sys
d=json.load(open('scan_1_2_3.json'))
ONE_BY_ONE={'Stackable Currency','Augment','Uncut Skill Gems','Uncut Support Gems','Uncut Spirit Gems','Rings','Amulets','Jewels','Charms','Waystones','Trial Coins','Support Gems','Skill Gems'}
def parse(x):
    L=x.split('\n'); cls=L[0].split(':',1)[1].strip(); rar=L[1].split(':',1)[1].strip(); name=L[2]
    base=L[3] if len(L)>3 and L[3]!='--------' else ''
    m=re.search(r'Stack Size: (\d+)/(\d+)',x)
    return dict(cls=cls,rar=rar,name=name,base=base,stack=(int(m.group(1)),int(m.group(2))) if m else None,text=x)
items=[]
for t in '123':
    tx=d[t]['text']; seen=set()
    for k,x in tx.items():
        if not x or k in seen: continue
        r,c=map(int,k.split(',')); p=parse(x)
        cells=[(r,c)]
        if p['cls'] not in ONE_BY_ONE:
            # flood fill identical text
            st=[(r,c)]; cells=set()
            while st:
                a,b=st.pop()
                if (a,b) in cells or not (0<=a<12 and 0<=b<12) or tx.get(f'{a},{b}')!=x: continue
                cells.add((a,b)); st+= [(a+1,b),(a-1,b),(a,b+1),(a,b-1)]
            cells=sorted(cells)
        for a,b in cells: seen.add(f'{a},{b}')
        rs=[a for a,_ in cells]; cs=[b for _,b in cells]
        h=max(rs)-min(rs)+1; w=max(cs)-min(cs)+1
        assert h*w==len(cells), (t,k,p['name'])
        items.append(dict(id=len(items),tab=int(t),r=min(rs),c=min(cs),h=h,w=w,**p))
print('items',len(items),[ (i['name'],i['h'],i['w']) for i in items if i['h']*i['w']>1])
json.dump(items,open('items.json','w'),indent=0)
