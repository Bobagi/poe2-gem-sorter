import json, re
items=json.load(open('items.json'))
CUR=["Scroll of Wisdom","Orb of Transmutation","Greater Orb of Transmutation","Transmutation Shard","Orb of Augmentation",
"Greater Orb of Augmentation","Regal Orb","Regal Shard","Orb of Alchemy","Exalted Orb","Chaos Orb","Vaal Orb","Orb of Chance",
"Chance Shard","Artificer's Orb","Lesser Jeweller's Orb","Greater Jeweller's Orb","Gemcutter's Prism","Glassblower's Bauble",
"Blacksmith's Whetstone","Armourer's Scrap","Arcanist's Etcher"]
TIER={'Lesser':0,'Greater':2,'Perfect':3}
def tier_split(n):
    w=n.split(' ',1)
    return (w[1],TIER[w[0]]) if w[0] in TIER and len(w)>1 else (n,1)
RAR={'Unique':0,'Rare':1,'Magic':2,'Normal':3}
def key(i):
    n=i['name']; cls=i['cls']
    if cls=='Stackable Currency':
        if n in CUR: return (1,0,CUR.index(n))
        if 'Essence' in n:
            b,t=tier_split(n); return (1,1,b.replace('Essence of ','').replace('the ',''),t)
        if 'Catalyst' in n: return (1,2,n)
        if n.startswith('Gnawed'): return (1,3,n)
        return (1,4,n)
    if cls=='Augment':
        if 'Soul Core' in n: return (1,6,n)
        b,t=tier_split(n); return (1,5,b,t)
    order2=['Rings','Amulets','Jewels','Charms','Mana Flasks','Life Flasks','Support Gems','Skill Gems']
    if cls in order2: return (2,order2.index(cls),RAR.get(i['rar'],9),i['base'] or n,n)
    order3=['Waystones','Trial Coins','Inscribed Ultimatum','Relics']
    if cls in order3: return (3,order3.index(cls),n)
    if cls.startswith('Uncut'):
        lvl=int(re.findall(r'\d+',n)[-1]); return (4,['Uncut Skill Gems','Uncut Support Gems','Uncut Spirit Gems'].index(cls),lvl)
    return (3,9,n)
# group = key[:2]; each group starts on a new row
GEM_BLOCK={0:0,1:6,2:10}  # tab4 start rows per gem type
def place_all():
    targets={}
    for tab in (1,2,3,4):
        its=sorted([i for i in items if key(i)[0]==tab],key=key)
        occ=set(); row0=0; prev=None
        for i in its:
            g=key(i)[:2]
            if g!=prev:
                if tab==4: row0=GEM_BLOCK[g[1]]
                else: row0=(max(a for a,_ in occ)+1) if occ else 0
                prev=g
            done=False
            for r in range(row0,12):
                for c in range(12):
                    cells={(r+a,c+b) for a in range(i['h']) for b in range(i['w'])}
                    if all(0<=x<12 and 0<=y<12 for x,y in cells) and not cells&occ:
                        occ|=cells; targets[i['id']]=(tab,r,c); done=True; break
                if done: break
            assert done, ('no room',tab,i['name'])
    return targets
T=place_all()
json.dump({str(k):v for k,v in T.items()},open('targets.json','w'))
for tab in (1,2,3,4):
    g=[['.']*12 for _ in range(12)]
    for i in items:
        t=T[i['id']]
        if t[0]!=tab: continue
        for a in range(i['h']):
            for b in range(i['w']): g[t[1]+a][t[2]+b]=i['cls'][0]
    print('tab',tab); print('\n'.join(''.join(r) for r in g))
