# PoE2 Gem Sorter · Path of Exile 2 stash sorter

**Free stash sorter for Path of Exile 2 (PoE2) on Windows.** It auto-sorts the **uncut gems** (Uncut Skill, Support and Spirit Gems) of a stash tab by type and level with one double click. A beta mode organizes your other stash tabs by category (currency, runes, rings, amulets, jewels, charms, waystones).
Ordenador automático de stash do Path of Exile 2: organiza as gemas (uncut gems) por tipo e nível com um clique duplo. Português abaixo.

![Gem tab being sorted](media/demo.gif)

Full demo (gem tab, then three tabs by category): [media/demo.mp4](media/demo.mp4)

> ⚠️ **Ban risk.** GGG does not allow programs that make several actions without one key press per action ([macro rules](https://www.pathofexile.com/forum/view-thread/2077975)). This tool does that. **Use at your own risk.**

## How to use (Windows)

1. Download **`poe2-gem-sorter.exe`** from [Releases](../../releases/latest).
2. In game, open the **Stash** on the tab with your gems. Keep **only uncut gems** in that tab.
3. Run `poe2-gem-sorter.exe`. It waits 3 seconds, brings the game to the front and starts.
4. **Do not touch the mouse** until it prints "Done, tab sorted and checked".

Stop anytime: **F12**, move the mouse, or switch to another window.

### Layout it makes

One block of rows per gem type: **Skill**, then **Support**, then **Spirit**. Each block goes from the **lowest level to the highest**, and the free rows of the block come right after the highest gems. New gems you pick up are almost always the highest level, so you drop them at the end of their block and the tab stays in order.

### Safety checks

It stops before the next click when:
- the game leaves the front, is minimized, moved or resized;
- the mouse moves by any hand other than its own;
- the gem it is about to pick is not the one it expects (read with Ctrl+C);
- after each chain of moves, the screen does not match the plan (a gem missing, one left on the cursor, a cell taken that should be empty);
- a click would land outside the stash grid.

It never brings the game back to the front after it started. If it stops with a gem on the cursor, drop it in an empty stash cell.

### Limits

- English game client. Normal (12x12) or quad (24x24) tab, stash in its default place on the left side.
- Tested at 1366x768 (gem sorter) and 2048x1152 (organizer); other resolutions are scaled from the window height.
- If a trade overlay window (Exiled Exchange 2, Awakened PoE Trade) pops up during the run, the check stops it: close the overlay and run again.

### With Python

Python 3.10+: double click `rodar.bat` (installs the requirements and runs `gem_sorter.py`). Tests: `python test_plan.py`.

### Beta: organize stash tabs 1 to 3 by category

`python organizer/organize.py` (stash open, do not touch the mouse). Tab 1: currency in crafting order, shards, essences, catalysts, bones, then runes and soul cores. Tab 2: rings, amulets, jewels, charms, flasks, support gems. Tab 3: waystones, trial coins, ultimatum, relics, everything else. Merges partial stacks of the same currency. Same safety checks, plus a check that each tab really opened. Python only, no exe yet.

---

## Português

> ⚠️ **Risco de ban.** A GGG proíbe programas que fazem várias ações sem uma tecla por ação ([regra de macros](https://www.pathofexile.com/forum/view-thread/2077975)). Esta ferramenta faz isso. **Use por sua conta e risco.**

1. Baixe o **`poe2-gem-sorter.exe`** em [Releases](../../releases/latest).
2. No jogo, abra o **Stash** na aba das gemas. Deixe **só gemas** nela.
3. Abra o `poe2-gem-sorter.exe`. Ele espera 3 segundos, coloca o jogo na frente e começa.
4. **Não mexa no mouse** até aparecer "Pronto, aba ordenada e conferida".

Para parar: **F12**, mexer o mouse ou trocar de janela. Se o Windows avisar "O Windows protegeu o computador", clique em **Mais informações > Executar assim mesmo** (o exe não tem assinatura paga; o código está todo aqui).

**Como fica a aba:** um bloco de linhas por tipo (Skill, Support, Spirit), cada um do nível mais baixo ao mais alto, com as linhas livres logo depois das gemas mais altas. Gema nova quase sempre é a de nível mais alto: é só soltar no fim do bloco dela.

**Travas:** para antes do próximo clique se o jogo sair da frente, se você mexer o mouse, se a gema não for a esperada, se a tela não bater com o plano depois de cada sequência de movimentos ou se um clique cairia fora da grade. Se parar com uma gema no cursor, solte-a numa casa vazia do bau.

**Beta, organizar as abas 1 a 3 por categoria:** `python organizer/organize.py`.

## FAQ

- **Is there an auto sort button in Path of Exile 2?** No. The game has no sort button for normal stash tabs; the paid Gem Stash Tab sorts gems on its own. This tool sorts a normal tab for free.
- **Does it read game memory or files?** No. It only looks at the screen, presses Ctrl+C over items (the game copies the item text) and clicks.
- **Can I get banned?** Yes, it is possible. See the warning above.

## License

MIT
