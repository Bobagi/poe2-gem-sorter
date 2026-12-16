"""Simulates the stash (pick up / drop / swap) and checks the click plan sorts it. Run: python test_plan.py"""
import random

from gem_sorter import click_plan, gem_key, layout


def text(cls, lvl):
    return f"Item Class: Uncut {cls} Gems\nRarity: Currency\nUncut {cls} Gem (Level {lvl})\n--------\n"


def simulate(items, chains):
    grid = dict(items)
    for chain in chains:
        hand = None
        for p in chain:
            hand, grid[p] = grid.get(p), hand
            if grid[p] is None:
                del grid[p]
        assert hand is None, "item left on cursor at the end of a chain"
    return grid


for n in (12, 24):
    for trial in range(300):
        cells = random.sample([(r, c) for r in range(n) for c in range(n)], random.randint(1, n * n * 3 // 4))
        items = {p: text(random.choice(["Skill", "Support", "Spirit"]), random.randint(1, 20)) for p in cells}
        keys = {p: gem_key(t) for p, t in items.items()}
        targets = layout(keys, n)
        assert len(targets) == len(keys)
        end = simulate(items, click_plan(keys, targets))
        assert {p: gem_key(t) for p, t in end.items()} == targets, (n, trial)
        # each type ascending by level in reading order
        for cls in {k[0] for k in keys.values()}:
            lv = [targets[p][2] for p in sorted(targets) if targets[p][0] == cls]
            assert lv == sorted(lv), (n, trial)
print("ok: 600 random tabs sorted correctly")
