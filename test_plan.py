"""Simulates the stash (pick up / drop / swap) and checks the click plan sorts it. Run: python test_plan.py"""
import random
from gem_sorter import layout, click_plan, gem_key

def text(cls, lvl):
    return f"Item Class: Uncut {cls} Gems\nRarity: Currency\nUncut {cls} Gem (Level {lvl})\n--------\n"

def simulate(items, clicks):
    grid, hand = dict(items), None
    for p in clicks:
        hand, grid[p] = grid.get(p), hand
        if grid[p] is None:
            del grid[p]
    assert hand is None, "item left on cursor"
    return grid

for n in (12, 24):
    for trial in range(300):
        cells = random.sample([(r, c) for r in range(n) for c in range(n)], random.randint(1, n * n * 3 // 4))
        items = {p: text(random.choice(["Skill", "Support", "Spirit"]), random.randint(1, 20)) for p in cells}
        keys, targets = layout(items, n)
        end = simulate(items, click_plan(keys, targets))
        assert {p: gem_key(t) for p, t in end.items()} == targets, (n, trial)
print("ok: 600 random tabs sorted correctly")
