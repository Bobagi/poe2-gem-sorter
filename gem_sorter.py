"""PoE2 Gem Sorter: sorts the uncut gems of the open stash tab by type and level.

How it works:
1. Finds the Path of Exile 2 window and the stash grid (12x12 normal tab or 24x24 quad tab).
2. Hovers every cell and presses Ctrl+C: the game copies the item text to the clipboard.
3. Builds the sorted layout (type, then level from high to low; each type starts on a new row).
4. Moves the gems with plain left clicks (pick up, drop/swap), one click at a time.
5. Reads the tab again and checks that every cell has the expected gem.

Stop at any time: press F12 or throw the mouse into a screen corner.
"""
import ctypes
import random
import re
import sys
import time

import keyboard
import mss
import numpy as np
import pyautogui
import pyperclip
import win32gui

ctypes.windll.user32.SetProcessDPIAware()
pyautogui.PAUSE = 0
pyautogui.FAILSAFE = True

WINDOW_TITLE = "Path of Exile 2"
# Stash grid measured at 1366x768 (UI scales with the window height):
# top-left corner at (11, 89), 12 cells of 37.333 px.
GRID_X = 11 / 768
GRID_Y = 89 / 768
GRID_SIZE = 448 / 768

stop = False


def on_stop():
    global stop
    stop = True


class Abort(Exception):
    pass


def say(msg):
    print(msg, flush=True)


def find_game():
    hwnd = win32gui.FindWindow(None, WINDOW_TITLE)
    if not hwnd:
        raise Abort("Path of Exile 2 nao esta aberto. / Path of Exile 2 is not running.")
    left, top = win32gui.ClientToScreen(hwnd, (0, 0))
    _, _, w, h = win32gui.GetClientRect(hwnd)
    return hwnd, left, top, w, h


def focus(hwnd):
    pyautogui.press("alt")  # lets Windows hand focus to another window
    win32gui.SetForegroundWindow(hwnd)
    time.sleep(0.6)


def grab(region):
    with mss.MSS() as s:
        img = s.grab(region)
    return np.asarray(img)[:, :, :3][:, :, ::-1].astype(np.float32)


class Grid:
    def __init__(self, left, top, h, n):
        self.n = n
        self.x0 = left + GRID_X * h
        self.y0 = top + GRID_Y * h
        self.size = GRID_SIZE * h
        self.cell = self.size / n

    def center(self, r, c, jitter=0.0):
        j = self.cell * jitter
        return (self.x0 + (c + 0.5) * self.cell + random.uniform(-j, j),
                self.y0 + (r + 0.5) * self.cell + random.uniform(-j, j))

    def lines_score(self, img, ox, oy):
        """How much darker the expected grid lines are than the cell interiors."""
        lum = img.mean(2)
        line, inner = [], []
        for i in range(1, self.n):
            p = self.x0 - ox + i * self.cell
            q = self.y0 - oy + i * self.cell
            line += [lum[:, int(round(p))].mean(), lum[int(round(q)), :].mean()]
            inner += [lum[:, int(p - self.cell / 2)].mean(), lum[int(q - self.cell / 2), :].mean()]
        return float(np.mean(inner) - np.mean(line))


def detect_grid(left, top, w, h):
    region = {"left": int(left + GRID_X * h), "top": int(top + GRID_Y * h),
              "width": int(GRID_SIZE * h) + 2, "height": int(GRID_SIZE * h) + 2}
    img = grab(region)
    best = None
    for n in (12, 24):
        g = Grid(left, top, h, n)
        s = g.lines_score(img, region["left"], region["top"])
        if best is None or s > best[0]:
            best = (s, g)
    say(f"Grade {best[1].n}x{best[1].n} detectada (contraste {best[0]:.1f}).")
    if best[0] < 3:
        raise Abort("Nao achei a aba do bau aberta na esquerda da tela. Abra o Stash na aba das gemas.\n"
                    "Could not find the open stash tab on the left side. Open the stash on the gem tab.")
    return best[1]


def read_cell(grid, r, c):
    """Hover the cell and copy the item text with Ctrl+C. Empty string = empty cell."""
    x, y = grid.center(r, c, 0.15)
    pyautogui.moveTo(x, y)
    time.sleep(0.06)
    for _ in range(3):
        pyperclip.copy("")
        pyautogui.keyDown("ctrl")
        pyautogui.press("c")
        pyautogui.keyUp("ctrl")
        for _ in range(8):
            time.sleep(0.03)
            txt = pyperclip.paste()
            if txt:
                return txt.replace("\r\n", "\n")
    return ""


def gem_key(text):
    lines = [ln.strip() for ln in text.split("\n") if ln.strip()]
    item_class = lines[0].split(":", 1)[-1].strip() if lines else ""
    name = lines[2] if len(lines) > 2 else ""
    nums = re.findall(r"\d+", name)
    level = int(nums[-1]) if nums else 0
    base = re.sub(r"\s*\(.*?\)\s*|\d+", "", name).strip()
    return item_class, base, level


def is_gem(text):
    first = text.split("\n", 1)[0]
    return "Gem" in first and "Stack Size" not in text


def scan(grid):
    items = {}
    for r in range(grid.n):
        for c in range(grid.n):
            if stop:
                raise Abort("Parado (F12). / Stopped (F12).")
            txt = read_cell(grid, r, c)
            if txt:
                items[(r, c)] = txt
    return items


def layout(items, n):
    keys = {p: gem_key(t) for p, t in items.items()}
    ordered = sorted(keys.items(), key=lambda kv: (kv[1][0], kv[1][1], -kv[1][2]))
    classes = sorted({k[0] for k in keys.values()})
    rows_needed = sum(-(-sum(1 for k in keys.values() if k[0] == cl) // n) for cl in classes)
    new_row_per_type = rows_needed <= n
    targets, r, c, prev = {}, 0, 0, None
    for _, k in ordered:
        if new_row_per_type and prev is not None and k[0] != prev and c:
            r, c = r + 1, 0
        if c == n:
            r, c = r + 1, 0
        targets[(r, c)] = k
        c += 1
        prev = k[0]
    return keys, targets


def click_plan(keys, targets):
    stay = {p for p, k in keys.items() if targets.get(p) == k}
    pool = {}
    for p, k in keys.items():
        if p not in stay:
            pool.setdefault(k, []).append(p)
    dest = {}
    for t, k in sorted(targets.items()):
        if t not in stay:
            dest[pool[k].pop(0)] = t
    clicks, occupied = [], set(keys)
    while dest:
        hold = next(iter(dest))
        clicks.append(hold)
        occupied.discard(hold)
        while True:
            t = dest.pop(hold)
            clicks.append(t)
            swapped = t in occupied
            occupied.add(t)
            if not swapped:
                break
            hold = t
    return clicks


def run_clicks(grid, hwnd, clicks):
    for i, (r, c) in enumerate(clicks):
        if stop:
            raise Abort(f"Parado no clique {i} (F12). Se ficou uma gema no cursor, solte num espaco vazio.")
        if win32gui.GetForegroundWindow() != hwnd:
            raise Abort(f"O jogo perdeu o foco no clique {i}. Se ficou uma gema no cursor, solte num espaco vazio.")
        x, y = grid.center(r, c, 0.12)
        pyautogui.moveTo(x, y, duration=random.uniform(0.04, 0.09))
        time.sleep(random.uniform(0.05, 0.09))
        pyautogui.click()
        time.sleep(random.uniform(0.14, 0.22))
        if (i + 1) % 20 == 0:
            say(f"  {i + 1}/{len(clicks)} cliques")


def main():
    say("=== PoE2 Gem Sorter ===")
    say("Deixe o Stash aberto na aba das gemas. F12 para parar.")
    say("Leave the stash open on the gem tab. F12 stops.\n")
    keyboard.add_hotkey("f12", on_stop)
    hwnd, left, top, w, h = find_game()
    for i in (3, 2, 1):
        say(f"Comecando em {i}... / Starting in {i}...")
        time.sleep(1)
    focus(hwnd)
    pyautogui.moveTo(left + w * 0.6, top + h * 0.8)
    time.sleep(0.3)
    grid = detect_grid(left, top, w, h)
    old_clip = pyperclip.paste()
    try:
        say("Lendo as gemas... / Reading the gems...")
        items = scan(grid)
        if not items:
            raise Abort("A aba esta vazia ou o Ctrl+C nao funcionou. / Tab is empty or Ctrl+C did not work.")
        bad = [p for p, t in items.items() if not is_gem(t)]
        if bad:
            r, c = bad[0]
            raise Abort(f"A aba tem itens que nao sao gema (linha {r + 1}, coluna {c + 1}). Deixe so gemas nela.\n"
                        f"The tab has non-gem items (row {r + 1}, column {c + 1}). Keep only gems in it.")
        keys, targets = layout(items, grid.n)
        clicks = click_plan(keys, targets)
        say(f"{len(items)} gemas, {len(clicks)} cliques. / {len(items)} gems, {len(clicks)} clicks.")
        if clicks:
            run_clicks(grid, hwnd, clicks)
        pyautogui.moveTo(left + w * 0.6, top + h * 0.8)
        say("Conferindo... / Checking...")
        after = scan(grid)
        wrong = [p for p, k in targets.items() if p not in after or gem_key(after[p]) != k]
        wrong += [p for p in after if p not in targets]
        if wrong:
            say(f"ATENCAO: {len(wrong)} casas diferentes do esperado. Rode de novo. / {len(wrong)} cells differ. Run again.")
        else:
            say("Pronto, aba ordenada. / Done, tab sorted.")
    finally:
        pyperclip.copy(old_clip or "")
        pyautogui.moveTo(left + w * 0.6, top + h * 0.8)


if __name__ == "__main__":
    try:
        main()
    except Abort as e:
        say(f"\n{e}")
    except pyautogui.FailSafeException:
        say("\nParado (mouse no canto). / Stopped (mouse in a corner).")
    if getattr(sys, "frozen", False):
        input("\nEnter para fechar. / Press Enter to close.")
