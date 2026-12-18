"""Um passo no jogo com as travas do lib e um print depois (para explorar telas novas gastando pouco).
Uso: python passo.py <acao> ... [--shot arq.png] [--crop x0,y0,x1,y1] [--meia]
acoes (coordenadas em pixels da tela do jogo):  click X Y | rclick X Y | cclick X Y (ctrl+clique) | move X Y
  | key NOME (esc, enter...) | type TEXTO | copy X Y (Ctrl+C, imprime o texto) | wait S
Varias acoes em sequencia: separar por ';'  ex.: python passo.py click 930 400 ; wait 1 --shot a.png"""
from lib import *
from lib import _L, _T
import sys
from PIL import Image
args = sys.argv[1:]; shotp = None; crop = None; meia = False
if '--shot' in args: i = args.index('--shot'); shotp = args[i+1]; del args[i:i+2]
if '--crop' in args: i = args.index('--crop'); crop = tuple(map(int, args[i+1].split(','))); del args[i:i+2]
if '--meia' in args: args.remove('--meia'); meia = True
focus_once()
acoes = ' '.join(args).split(';')
try:
    for a in acoes:
        p = a.split()
        if not p: continue
        c = p[0]
        if c in ('click', 'rclick', 'cclick', 'move'):
            x, y = int(p[1]) + _L, int(p[2]) + _T
            mv(x, y); time.sleep(0.08); focus()
            if c == 'click': pyautogui.click()
            elif c == 'rclick': pyautogui.click(button='right')
            elif c == 'cclick':
                pyautogui.keyDown('ctrl'); time.sleep(0.04); pyautogui.click(); time.sleep(0.04); pyautogui.keyUp('ctrl')
            time.sleep(0.25)
        elif c == 'key': focus(); pyautogui.press(p[1]); time.sleep(0.25)
        elif c == 'hotkey': focus(); pyautogui.hotkey(*p[1:]); time.sleep(0.2)
        elif c == 'type': focus(); pyautogui.write(a.split(None, 1)[1], interval=0.03); time.sleep(0.2)
        elif c == 'wait': time.sleep(float(p[1]))
        elif c == 'copy':
            mv(int(p[1]) + _L, int(p[2]) + _T); time.sleep(0.1); focus(); pyperclip.copy('')
            pyautogui.keyDown('ctrl'); pyautogui.press('c'); pyautogui.keyUp('ctrl'); time.sleep(0.2)
            print(pyperclip.paste().replace('\r\n', '\n'))
        else: raise Abort('acao desconhecida ' + c)
except Abort as e: print('PAROU', e); sys.exit(1)
if shotp:
    time.sleep(0.4); img = shot()
    im = Image.fromarray(img.astype('uint8'))  # shot() ja devolve RGB
    if crop: im = im.crop(crop)
    if meia: im = im.resize((im.width // 2, im.height // 2))
    im.save(shotp); print('shot', shotp, im.size)
