# Workflow: onboarding — save the user's brand BEFORE the first video

Run this right after installing the skill, and any time a branded video is requested but `vstudio brand show`
says `NO BRAND`. The user is a complete beginner: plain Portuguese, short messages, one topic per message, an
example in every question, and "se não souber, escreva *pula*" everywhere. Never show JSON, paths or commands.

Goal: a file `marca/MARCA.md` in the folder where Claude Code is open (plus `marca/logo.*` and font files), and a
line `@marca/MARCA.md` in that folder's `CLAUDE.md`, so every future conversation already knows the business.
`vstudio brand init` does all of that.

## 0. Before asking anything
- `vstudio brand show` → if a brand exists, say "Já tenho sua marca salva (<nome>). Quer mudar algo?" and stop here.
- Note the current folder. If it is the home folder or Desktop, that's fine (the brand is also remembered for the
  whole computer), but tell the user at the end: "da próxima vez, abra o Claude Code nesta mesma pasta".

## 1. The conversation (4 short rounds; adapt the wording, keep it this simple)

**Round 1 — the business**
> Antes de editar seus vídeos, quero conhecer seu negócio, para nada ficar genérico. São 4 perguntinhas rápidas.
>
> **1/4 — Me conta do seu negócio:** qual o nome, o que você vende ou faz, e para quem?
> Exemplo: "Café Aurora, cafeteria artesanal em BH, para quem trabalha de casa".

**Round 2 — the look** (files are dragged into the chat; accept "pula")
> **2/4 — A cara da sua marca.** Pode mandar o que tiver:
> - **Logo:** arraste o arquivo aqui (PNG, de preferência sem fundo; ou SVG).
> - **Cores:** os códigos (ex.: #C2410C), o nome ("laranja queimado") ou "pega do logo".
> - **Fonte:** arraste o arquivo da fonte (.ttf ou .otf), diga o nome, ou "tanto faz".
- Colors from the logo: `vstudio brand colors <logo>` → propose the most saturated as the accent ("Achei estas
  cores no seu logo: laranja #FC8424. Uso esse como cor principal?" — only if they asked you to pick; otherwise
  just use it and say so in the summary). Convert color names to hex yourself.
- A font name that isn't one of the bundled families (`references/styles.md`, "Bundled fonts"): say you'll use
  the closest bundled one unless they send the file; never download fonts from random sites.
- No logo: fine — the brand name is used as text.

**Round 3 — where people find them**
> **3/4 — Onde te encontram?** Seu @ do Instagram (ou TikTok), seu site (se tiver), e a frase que você usa para
> chamar o cliente no fim dos vídeos. Exemplo: "@cafeaurora, cafeaurora.com.br, Peça pelo iFood".
> Se tiver um slogan, manda também.

**Round 4 — the style** (show, don't describe)
1. Save what you have so far: `vstudio brand init --dir "<folder Claude Code is open in>" --data '{...}' --logo <file>
   --font-display <file>` (it merges; call it again later). **Always pass `--dir`** with the user's folder — never
   the skill's folder (the command refuses that). Accents/quotes and Windows: write the JSON to a file and pass
   `--data @dados-marca.json`.
2. `vstudio brand preview --dir "<user folder>" --styles all -o "<user folder>/marca/estilos.png"` → one image: their logo, slogan and call to action in
   the 5 styles (rows: 1 criador, 2 comercial, 3 editorial, 4 documental, 5 cinema). Look at it first.
> **4/4 — Qual desses tem mais a cara da sua marca?** (manda a imagem) Responda com o número.
> Se preferir, me diga um perfil ou vídeo que você admira, ou como você fala com seus clientes
> (sério, divertido, acolhedor…).
- If the brand has its own font file, the 5 options differ mostly in colors and layout (the brand font is used in
  all of them) — that's expected; say "a fonte é a sua em todos".
- A reference profile/video → choose the closest style (as in `briefing.md` step 3) and save it in `references`.
- "Tanto faz" → `comercial` for products/services, `criador` for personal brands/creators, `editorial` for
  premium/design, `documental` for stories/causes, `cinema` for events/travel/weddings.

## 2. Save and confirm
`vstudio brand init --dir "<user folder>" --data '{"style": "<id>", "tone": "...", "references": [...]}'` (merges),
then `vstudio brand preview --dir "<user folder>" -o "<user folder>/marca/previa.png"` and send it:
> Pronto, salvei sua marca! 🎉 *(one emoji is fine here)* De agora em diante todo vídeo sai com seu logo, suas
> cores, sua fonte e seu @, sem você precisar repetir. Ficou assim: (imagem)
>
> Se quiser mudar algo, é só falar (ex.: "troca a cor para verde").
>
> **Agora me manda seu primeiro vídeo:** arraste o arquivo aqui e me diga onde vai postar.
> Não tem vídeo? Me diga o assunto que eu faço só com animações.

Then continue with `workflows/briefing.md` (it will skip questions the brand already answers).

## Fields (`vstudio brand init --data`)
`name`, `about`, `audience`, `tone`, `style` (criador|comercial|editorial|documental|cinema),
`colors` {`accent`, optional `ink` text, `paper` background — hex only}, `fonts` {`display`, `body`: a bundled
family name or use `--font-display/--font-body <file>`}, `handle`, `website`, `cta`, `tagline`, `references` [],
`avoid`. Files: `--logo`, `--font-display`, `--font-body` (copied into `marca/`).
Only override `ink`/`paper` when the user insists on brand background colors: the style already picks readable ones.

## Using the brand in every video
- Projects: `"brand": "auto"` at the top level (finds `marca/MARCA.md` from the project's folder upwards; a path
  also works, relative to the project file). Style, colors, fonts, logo (`logo-reveal`, `logo-bug`), @ (`cta-end`,
  `end-screen`, `social-handle`), site and call to action fill in automatically; params you set still win.
  Another style for one video: also set `"style": "cinema"`.
- Single animations: `vstudio motion cta-end --brand auto --still 2`.
- Missing pieces stay out: no @ → don't add `social-handle`; no logo → `logo-reveal` shows the name as text.
- In the plan message, name the brand ("com a marca Padaria Pão Quente") so a wrong brand is caught early.
- Write titles and captions in the brand's tone, for its audience.
