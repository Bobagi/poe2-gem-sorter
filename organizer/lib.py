"""Shared helpers: window, grid geometry (scaled from 1366x768), safe mouse moves and checks.
Every move checks the game is in front and the mouse was not moved by the user; it never re-focuses."""
import ctypes, os, time, random, json, re
import numpy as np, mss, mss.tools, pyautogui, pyperclip, win32gui
ctypes.windll.user32.SetProcessDPIAware()
pyautogui.PAUSE=0; pyautogui.FAILSAFE=True
H=win32gui.FindWindow(None,"Path of Exile 2")
_L,_T=win32gui.ClientToScreen(H,(0,0)); _W,_HH=win32gui.GetClientRect(H)[2:]
S=_HH/768
P=37.333*S; X0=_L+11*S; Y0=_T+89*S
TABS={t:(_L+x*S,_T+78*S) for t,x in {1:172,2:215,3:257,4:299}.items()}
def sp(x,y): return (_L+x*S,_T+y*S)
class Abort(Exception): pass
LAST=[None]
PAUSED=os.path.join(os.path.expanduser('~'),'.claude','PAUSED')
def focus_once():
    if win32gui.GetForegroundWindow()==H: return
    pyautogui.moveTo(*sp(700,300)); pyautogui.press('alt'); win32gui.SetForegroundWindow(H); time.sleep(0.8)
def focus():
    # strict: never re-focus, stop instead
    while os.path.exists(PAUSED): time.sleep(0.25)  # emergency pause key (F9): hold before every click, then recheck below
    if win32gui.GetForegroundWindow()!=H or win32gui.IsIconic(H): raise Abort('game lost focus')
    if LAST[0] is not None:
        x,y=pyautogui.position()
        if abs(x-LAST[0][0])>4 or abs(y-LAST[0][1])>4: raise Abort('user moved mouse')
def mv(x,y):
    focus(); pyautogui.moveTo(x,y,duration=random.uniform(0.04,0.08)); time.sleep(0.03); LAST[0]=pyautogui.position()
def center(r,c,j=0.12):
    return X0+(c+0.5)*P+random.uniform(-j,j)*P, Y0+(r+0.5)*P+random.uniform(-j,j)*P
def park(): mv(*sp(236,560)); time.sleep(0.25)
def shot(path=None):
    with mss.MSS() as s:
        # only the game window, on whichever monitor it is; pixels keep absolute screen coordinates
        i=s.grab({'left':_L,'top':_T,'width':_W,'height':_HH})
        if path: mss.tools.to_png(i.rgb,i.size,output=path)
        o=np.zeros((_T+_HH,_L+_W,3),np.float32); o[_T:,_L:]=np.asarray(i)[:,:,:3][:,:,::-1]
        return o
def occupancy(img):
    occ={}
    for r in range(12):
        for c in range(12):
            x=int(X0+c*P); y=int(Y0+r*P); m=int(4*S)
            cell=img[y+m:y+int(P)-m,x+m:x+int(P)-m]
            occ[(r,c)]=float(cell.std()+cell.mean())
    return occ
def tab_light(img):
    return {t:float(img[int(Y0-6*S):int(Y0-1*S),int(x-10*S):int(x+10*S)].mean()) for t,(x,y) in TABS.items()}
def active_tab():
    b=tab_light(shot()); return max(b,key=b.get)
def goto_tab(t):
    mv(*TABS[t]); time.sleep(0.3); focus(); pyautogui.click(); time.sleep(0.6)
    mv(*sp(236,60)); time.sleep(0.3)
    a=active_tab()
    if a!=t: raise Abort(f'tab switch failed: wanted {t} got {a}')
def copy_at(r,c,tries=3):
    mv(*center(r,c)); time.sleep(0.07)
    for _ in range(tries):
        focus(); pyperclip.copy('')
        pyautogui.keyDown('ctrl'); pyautogui.press('c'); pyautogui.keyUp('ctrl')
        for _ in range(10):
            time.sleep(0.03); t=pyperclip.paste()
            if t: return t.replace('\r\n','\n')
    return ''
def scan(cells):
    return {f"{r},{c}":copy_at(r,c) for r,c in cells}
def click(r,c):
    mv(*center(r,c)); time.sleep(random.uniform(0.05,0.09)); focus()
    pyautogui.click(); time.sleep(random.uniform(0.15,0.22))

def occupied_set(img=None):
    if img is None: img=shot()
    return {k for k,v in occupancy(img).items() if v>40}
# inventory grid (12x5), measured at 1366x768 and scaled
IX0=_L+903*S; IY0=_T+420*S; IP=37.45*S
def inv_center(r,c): return IX0+(c+0.5)*IP, IY0+(r+0.5)*IP
