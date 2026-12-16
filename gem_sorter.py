"""PoE2 Gem Sorter: sorts the uncut gems of the open stash tab by type and level.

How it works:
1. Finds the Path of Exile 2 window and the stash grid (12x12 normal tab or 24x24 quad tab).
2. Looks at the screen to find the occupied cells, hovers each one and presses Ctrl+C:
   the game copies the item text to the clipboard.
3. Builds the layout: one block of rows per gem type (Skill, Support, Spirit), each block in
   ascending level order, so the highest gems sit at the end of the block, right next to the
   free space where new (higher) gems are dropped.
4. Moves the gems with plain left clicks (pick up, drop/swap), one click at a time.

Safety (it stops at once, before the next click, when):
- the game window is not in front, is minimized, moved or resized;
- you move the mouse (any movement it did not make);
- you press F12, or the mouse hits a screen corner;
- the gem it is about to pick is not the one it expects (checked with Ctrl+C);
- after each chain of moves the screen does not match what it expects
  (a gem missing, one left on the cursor, a cell taken that should be empty);
- a click would land outside the stash grid.
It never brings the game back to the front after it started.
"""
import ctypes
import math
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
TYPE_ORDER = ["Uncut Skill Gems", "Uncut Support Gems", "Uncut Spirit Gems"]
OCCUPIED_MIN = 40  # mean+std brightness of a cell: empty is about 10, a gem about 140

stop = False


def on_stop():
    global stop
    stop = True


class Abort(Exception):
    pass


def say(msg):
    print(msg, flush=True)


CURSOR_TIP = ("Se ficou uma gema presa no cursor, solte-a numa casa vazia do bau.\n"
              "If a gem is stuck on the cursor, drop it in an empty stash cell.")


def grab(region):
    with mss.MSS() as s:
        img = s.grab(region)
    return np.asarray(img)[:, :, :3][:, :, ::-1].astype(np.float32)


class Game:
    """Every mouse move, click and key press goes through here and is checked first."""

    def __init__(self):
        self.hwnd = win32gui.FindWindow(None, WINDOW_TITLE)
        if not self.hwnd:
            raise Abort("Path of Exile 2 nao esta aberto. / Path of Exile 2 is not running.")
        self.rect = None
        self.last = None
        self.actions = 0
        self.max_actions = 0

    def client(self):
        left, top = win32gui.ClientToScreen(self.hwnd, (0, 0))
        _, _, w, h = win32gui.GetClientRect(self.hwnd)
        return left, top, w, h

    def bring_front_once(self):
        if win32gui.GetForegroundWindow() != self.hwnd:
            # Alt lets Windows hand focus over. Only when the game is NOT in front:
            # Alt over an item in game opens a pinned "Inspect" tooltip that hides the stash.
            pyautogui.press("alt")
            win32gui.SetForegroundWindow(self.hwnd)
            time.sleep(0.8)
        self.rect = self.client()

    def check(self):
        if stop:
            raise Abort("Parado com F12. / Stopped with F12.")
        if win32gui.GetForegroundWindow() != self.hwnd or win32gui.IsIconic(self.hwnd):
            raise Abort("O jogo saiu da frente: parei. / The game lost focus: stopped.")
        if self.client() != self.rect:
            raise Abort("A janela do jogo mudou de tamanho ou lugar: parei. / Game window changed: stopped.")
        if self.last is not None:
            x, y = pyautogui.position()
            if abs(x - self.last[0]) > 4 or abs(y - self.last[1]) > 4:
                raise Abort("Voce mexeu o mouse: parei. / You moved the mouse: stopped.")
        self.actions += 1
        if self.max_actions and self.actions > self.max_actions:
            raise Abort("Acoes demais para esta aba, algo esta errado: parei. / Too many actions: stopped.")

    def move(self, x, y, grid, allow_outside=False):
        if not allow_outside and not grid.inside(x, y):
            raise Abort(f"Clique fora da grade evitado ({x:.0f},{y:.0f}). / Click outside the grid blocked.")
        self.check()
        pyautogui.moveTo(x, y, duration=random.uniform(0.04, 0.08))
        time.sleep(0.03)
        self.last = pyautogui.position()

    def click(self, x, y, grid):
        self.move(x, y, grid)
        time.sleep(random.uniform(0.05, 0.08))
        self.check()
        pyautogui.click()
        time.sleep(random.uniform(0.15, 0.22))

    def copy_text(self):
        for _ in range(3):
            self.check()
            pyperclip.copy("")
            pyautogui.keyDown("ctrl")
            pyautogui.press("c")
            pyautogui.keyUp("ctrl")
            for _ in range(10):
                time.sleep(0.03)
                txt = pyperclip.paste()
                if txt:
                    return txt.replace("\r\n", "\n")
        return ""


class Grid:
    def __init__(self, left, top, h, n):
        self.n = n
        self.x0 = left + GRID_X * h
        self.y0 = top + GRID_Y * h
        self.size = GRID_SIZE * h
        self.cell = self.size / n
        self.region = {"left": int(self.x0), "top": int(self.y0),
                       "width": int(self.size) + 2, "height": int(self.size) + 2}

    def center(self, r, c, jitter=0.0):
        j = self.cell * jitter
        return (self.x0 + (c + 0.5) * self.cell + random.uniform(-j, j),
                self.y0 + (r + 0.5) * self.cell + random.uniform(-j, j))

    def inside(self, x, y):
        return self.x0 + 2 <= x <= self.x0 + self.size - 2 and self.y0 + 2 <= y <= self.y0 + self.size - 2

    def park_point(self):
        """Below the grid, inside the stash panel: no tooltip covers the grid from here."""
        return self.x0 + self.size / 2, self.y0 + self.size + self.cell * 0.9

    def lines_score(self, img):
        lum = img.mean(2)
        line, inner = [], []
        for i in range(1, self.n):
            p = i * self.cell + (self.x0 - self.region["left"])
            q = i * self.cell + (self.y0 - self.region["top"])
            line += [lum[:, int(round(p))].mean(), lum[int(round(q)), :].mean()]
            inner += [lum[:, int(p - self.cell / 2)].mean(), lum[int(q - self.cell / 2), :].mean()]
        return float(np.mean(inner) - np.mean(line))

    def occupied(self):
        img = grab(self.region)
        out = set()
        m = max(2, int(self.cell * 0.12))
        for r in range(self.n):
            for c in range(self.n):
                x = int((self.x0 - self.region["left"]) + c * self.cell)
                y = int((self.y0 - self.region["top"]) + r * self.cell)
                cell = img[y + m:y + int(self.cell) - m, x + m:x + int(self.cell) - m]
                if cell.mean() + cell.std() > OCCUPIED_MIN:
                    out.add((r, c))
        return out


def detect_grid(game):
    left, top, w, h = game.rect
    best = None
    for n in (12, 24):
        g = Grid(left, top, h, n)
        s = g.lines_score(grab(g.region))
        if best is None or s > best[0]:
            best = (s, g)
    if best[0] < 3:
        raise Abort("Nao achei a aba do bau aberta na esquerda da tela. Abra o Stash na aba das gemas.\n"
                    "Could not find the open stash tab on the left side. Open the stash on the gem tab.")
    say(f"Grade {best[1].n}x{best[1].n} encontrada. / {best[1].n}x{best[1].n} grid found.")
    return best[1]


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


def park(game, grid):
    x, y = grid.park_point()
    game.move(x, y, grid, allow_outside=True)
    time.sleep(0.35)


def stable_occupied(game, grid):
    """Mouse off the grid, then two equal screen reads in a row (an item tooltip can linger)."""
    park(game, grid)
    prev = grid.occupied()
    for _ in range(10):
        time.sleep(0.3)
        cur = grid.occupied()
        if cur == prev:
            return cur
        prev = cur
    raise Abort("A tela nao parou de mudar: parei. / The screen kept changing: stopped.")


def scan(game, grid):
    cells = sorted(stable_occupied(game, grid))
    items = {}
    for r, c in cells:
        game.move(*grid.center(r, c, 0.12), grid)
        time.sleep(0.12)
        txt = game.copy_text()
        if not txt:
            raise Abort(f"Nao consegui ler a casa (linha {r + 1}, coluna {c + 1}). / Could not read a cell.")
        items[(r, c)] = txt
    return items


def type_rank(cls):
    return TYPE_ORDER.index(cls) if cls in TYPE_ORDER else len(TYPE_ORDER)


def layout(keys, n):
    """One block of rows per gem type, ascending level; spare rows shared out by size."""
    classes = sorted({k[0] for k in keys.values()}, key=lambda cl: (type_rank(cl), cl))
    count = {cl: sum(1 for k in keys.values() if k[0] == cl) for cl in classes}
    rows = {cl: math.ceil(count[cl] / n) for cl in classes}
    spare = n - sum(rows.values())
    if spare >= 0:
        total = sum(count.values())
        extra = {cl: int(spare * count[cl] / total) for cl in classes}
        for cl in sorted(classes, key=lambda cl: -count[cl])[:spare - sum(extra.values())]:
            extra[cl] += 1
        rows = {cl: rows[cl] + extra[cl] for cl in classes}
    targets, start = {}, 0
    for cl in classes:
        mine = sorted((k for k in keys.values() if k[0] == cl), key=lambda k: (k[1], k[2]))
        for i, k in enumerate(mine):
            targets[(start + i // n, i % n) if spare >= 0 else None] = k
        if spare < 0:
            break
        start += rows[cl]
    if spare < 0:  # does not fit with one block per type: pack everything in reading order
        ordered = sorted(keys.values(), key=lambda k: (type_rank(k[0]), k[0], k[1], k[2]))
        targets = {(i // n, i % n): k for i, k in enumerate(ordered)}
    return targets


def click_plan(keys, targets):
    """Chains of clicks: pick a gem, drop it on its target (swapping), until a drop lands on an empty cell."""
    stay = {p for p, k in keys.items() if targets.get(p) == k}
    pool = {}
    for p, k in keys.items():
        if p not in stay:
            pool.setdefault(k, []).append(p)
    dest = {}
    for t, k in sorted(targets.items()):
        if t not in stay:
            dest[pool[k].pop(0)] = t
    chains, occupied = [], set(keys)
    while dest:
        hold = next(iter(dest))
        chain = [hold]
        occupied.discard(hold)
        while True:
            t = dest.pop(hold)
            chain.append(t)
            swapped = t in occupied
            occupied.add(t)
            if not swapped:
                break
            hold = t
        chains.append(chain)
    return chains


def run(game, grid, keys, chains, targets):
    state = dict(keys)  # cell -> key, kept in step with every click
    done = 0
    total = sum(len(ch) for ch in chains)
    for chain in chains:
        start = chain[0]
        game.move(*grid.center(*start, 0.12), grid)
        time.sleep(0.2)
        got = gem_key(game.copy_text())
        if got != state[start]:
            time.sleep(0.3)
            got = gem_key(game.copy_text())
        if got != state[start]:
            raise Abort(f"A gema na casa {start} nao e a esperada ({got} em vez de {state[start]}): parei sem mexer.\n"
                        "Unexpected gem in a cell: stopped without moving it.")
        hand = None
        for cell in chain:
            game.click(*grid.center(*cell, 0.12), grid)
            hand, placed = state.pop(cell, None), hand
            if placed is not None:
                state[cell] = placed
            done += 1
        if hand is not None:
            raise Abort("Plano inconsistente: parei. " + CURSOR_TIP)
        seen = stable_occupied(game, grid)
        if seen != set(state):
            missing = sorted(set(state) - seen)[:3]
            extra = sorted(seen - set(state))[:3]
            raise Abort(f"A tela nao bate com o esperado (faltando {missing}, sobrando {extra}): parei.\n"
                        f"Screen does not match the plan: stopped.\n{CURSOR_TIP}")
        say(f"  {done}/{total} cliques conferidos / clicks checked")
    return state


def main():
    say("=== PoE2 Gem Sorter ===")
    say("Deixe o Stash aberto na aba das gemas e NAO mexa no mouse. F12 ou mexer o mouse para.")
    say("Leave the stash open on the gem tab and DO NOT touch the mouse. F12 or moving the mouse stops.\n")
    keyboard.add_hotkey("f12", on_stop)
    game = Game()
    for i in (3, 2, 1):
        say(f"Comecando em {i}... / Starting in {i}...")
        time.sleep(1)
    game.bring_front_once()
    grid = detect_grid(game)
    game.max_actions = grid.n * grid.n * 8
    old_clip = pyperclip.paste()
    try:
        say("Lendo as gemas... / Reading the gems...")
        items = scan(game, grid)
        if not items:
            raise Abort("A aba esta vazia. / The tab is empty.")
        bad = [p for p, t in items.items() if not is_gem(t)]
        if bad:
            r, c = bad[0]
            raise Abort(f"A aba tem itens que nao sao gema (linha {r + 1}, coluna {c + 1}). Deixe so gemas nela.\n"
                        f"The tab has non-gem items (row {r + 1}, column {c + 1}). Keep only gems in it.")
        keys = {p: gem_key(t) for p, t in items.items()}
        targets = layout(keys, grid.n)
        chains = click_plan(keys, targets)
        say(f"{len(items)} gemas, {sum(len(c) for c in chains)} cliques. / "
            f"{len(items)} gems, {sum(len(c) for c in chains)} clicks.")
        run(game, grid, keys, chains, targets)
        say("Pronto, aba ordenada e conferida. / Done, tab sorted and checked.")
    finally:
        pyperclip.copy(old_clip or "")


if __name__ == "__main__":
    try:
        main()
    except Abort as e:
        say(f"\n{e}")
    except pyautogui.FailSafeException:
        say(f"\nParado (mouse no canto). / Stopped (mouse in a corner).\n{CURSOR_TIP}")
    if getattr(sys, "frozen", False):
        input("\nEnter para fechar. / Press Enter to close.")
