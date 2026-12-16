# PoE2 Gem Sorter

Ordena sozinho as **Uncut Gems** de uma aba do stash do **Path of Exile 2**: agrupa por tipo (Skill, Spirit, Support) e põe do nível mais alto para o mais baixo.
Sorts the **Uncut Gems** of a **Path of Exile 2** stash tab by type and level, automatically. English below.

> ⚠️ **Risco de ban.** A GGG proíbe programas que fazem várias ações sem você apertar uma tecla para cada uma ([regra de macros](https://www.pathofexile.com/forum/view-thread/2077975)). Esta ferramenta faz exatamente isso. **Use por sua conta e risco.**

## Como usar (Windows)

1. Baixe o **`poe2-gem-sorter.exe`** em [Releases](../../releases/latest).
2. No jogo, abra o **Stash** na aba onde estão as gemas. Deixe **só gemas** nessa aba.
3. Abra o `poe2-gem-sorter.exe`. Ele espera 3 segundos, coloca o jogo na frente e começa sozinho.
4. Não mexa no mouse até aparecer **"Pronto, aba ordenada"**.

Para parar a qualquer momento: aperte **F12** ou jogue o mouse num **canto da tela**.

Se o Windows avisar "O Windows protegeu o computador", clique em **Mais informações > Executar assim mesmo** (o exe não tem assinatura paga; o código está todo aqui no `gem_sorter.py`).

### Como funciona

- Passa o mouse em cada casa e aperta **Ctrl+C** (o próprio jogo copia o texto do item).
- Calcula a ordem e move as gemas com **clique simples** (pega, solta, troca), um clique por vez.
- No final lê a aba de novo e confere casa por casa.

### Limites

- Jogo em **inglês** e aba **normal (12x12)** ou **quad (24x24)**.
- Stash aberto no lugar padrão (lado esquerdo da tela).
- Se tiver o Exiled Exchange 2 ou Awakened PoE Trade aberto e alguma janela deles aparecer, feche-os antes.
- Se o final disser que algumas casas ficaram diferentes, rode de novo.

### Com Python (opcional)

Tem Python 3.10+? Dê dois cliques no `rodar.bat` (instala as dependências e roda o `gem_sorter.py`).

---

## English

> ⚠️ **Ban risk.** GGG does not allow programs that do several actions without one key press per action ([macro rules](https://www.pathofexile.com/forum/view-thread/2077975)). This tool does that. **Use at your own risk.**

1. Download **`poe2-gem-sorter.exe`** from [Releases](../../releases/latest).
2. In game, open the **Stash** on the tab with your gems. Keep **only gems** in that tab.
3. Run `poe2-gem-sorter.exe`. It waits 3 seconds, brings the game to the front and starts.
4. Do not touch the mouse until it prints **"Done, tab sorted"**.

Stop anytime with **F12** or by moving the mouse into a **screen corner**.

It hovers each cell, presses **Ctrl+C** to read the item text the game copies, then moves the gems with plain left clicks and checks the result at the end. English client, normal (12x12) or quad (24x24) tab, stash in its default place on the left. Close trade overlays (Exiled Exchange 2, Awakened PoE Trade) if their windows pop up.

## Licença / License

MIT
