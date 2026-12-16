from lib import *
import sys
focus_once()
out={}
for t in [int(a) for a in sys.argv[1:]]:
    goto_tab(t); park(); time.sleep(0.8)
    img=shot(f'tab{t}.png'); occ=occupancy(img)
    cells=[k for k,v in occ.items()]
    out[t]={'occ':{f"{r},{c}":v for (r,c),v in occ.items()}, 'text':scan(cells)}
    park()
json.dump(out,open('scan_'+'_'.join(sys.argv[1:])+'.json','w'),indent=0)
print('ok')
