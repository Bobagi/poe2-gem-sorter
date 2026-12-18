"""Le o texto (Ctrl+C) de toda casa ocupada das abas pedidas e do inventario.
Uso: python scan_items.py 1 2 3 4 inv   (ou shop / earn com a Merchant's Tab aberta)   ->  scan_items.json  {aba: {"r,c": texto}}  (aba "inv" = inventario 5x12)
So le casa ocupada (medida pela tela), entao e rapido. Mesmas travas do lib (foco, mouse)."""
from lib import *
import sys, os
THR = 30  # casa vazia ~9, item >= 60 (1920x1080 e 1366x768)
def cell_val(img, x, y, p):
    m = int(4*S); c = img[int(y)+m:int(y+p)-m, int(x)+m:int(x+p)-m]; return float(c.std()+c.mean())
def inv_cells(img):
    return [(r, c) for r in range(5) for c in range(12) if cell_val(img, IX0+c*IP, IY0+r*IP, IP) > THR]
def copy_xy(x, y):
    mv(x, y); time.sleep(0.07)
    for _ in range(3):
        focus(); pyperclip.copy('')
        pyautogui.keyDown('ctrl'); pyautogui.press('c'); pyautogui.keyUp('ctrl')
        for _ in range(10):
            time.sleep(0.03); t = pyperclip.paste()
            if t: return t.replace('\r\n', '\n')
    return ''
if __name__ == '__main__':
    out_path = os.environ.get('SCAN_OUT', 'scan_items.json')
    focus_once(); out = {}
    for a in sys.argv[1:]:
        if a in ('shop', 'earn'):  # Merchant's Tab da Ange aberta (aba Shop ou Earnings ja selecionada): grade 12x12 27 px*S abaixo do stash
            Y1 = Y0 + 27*S; park(); time.sleep(0.5); img = shot()
            cells = [(r, c) for r in range(12) for c in range(12) if cell_val(img, X0+c*P, Y1+r*P, P) > THR]
            out[a] = {f"{r},{c}": copy_xy(X0+(c+.5)*P, Y1+(r+.5)*P) for r, c in cells}
        elif a == 'inv':
            park(); time.sleep(0.5); cells = inv_cells(shot())
            out['inv'] = {f"{r},{c}": copy_xy(*inv_center(r, c)) for r, c in cells}
        else:
            t = int(a); goto_tab(t); park(); time.sleep(0.6)
            cells = [k for k, v in occupancy(shot(f'tab{t}.png')).items() if v > THR]
            out[a] = scan(cells)
        print(a, len(out[a]), 'casas', flush=True)
        json.dump(out, open(out_path, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    park(); print('ok')
