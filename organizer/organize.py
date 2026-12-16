"""BETA: organizes stash tabs 1, 2 and 3 of Path of Exile 2 by category.

Tab 1: currency (orbs in crafting order, shards, essences, catalysts, bones, others), then runes and soul cores.
Tab 2: rings, amulets, jewels, charms, flasks, support gems.
Tab 3: waystones, trial coins, ultimatum, relics and anything else.
(Tab 4 is left for gems: use gem_sorter.py.)

Run with the stash open, the game in front, and do not touch the mouse. Same safety as gem_sorter:
stops when the game loses focus, the mouse moves, a tab does not open or the screen differs from the plan.
Partial stacks of the same currency are merged when they fit in one stack.
"""
import subprocess, sys, os
here = os.path.dirname(os.path.abspath(__file__))
os.chdir(here)
for step in (["scanall.py", "1", "2", "3"], ["planner.py"], ["layout.py"], ["execute.py", "rest"]):
    print(">>", " ".join(step), flush=True)
    r = subprocess.run([sys.executable] + step)
    if r.returncode != 0:
        sys.exit("Parado nesta etapa. / Stopped at this step.")
print("Pronto. / Done.")
