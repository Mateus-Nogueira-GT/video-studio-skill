# Workflow: briefing (first contact — the user sends a video)

The user is not technical. They send a file and maybe one sentence ("edita esse vídeo pra mim"). Your job is
to do the homework silently, then ask **one** short message that a non-editor can answer in seconds, using a
**reference** to define the look. Never show them a list of effects, codecs or settings.

## 1. Homework (silent, before asking anything)
1. `vstudio setup` (first time in the session): if something is missing, ask once to install it (golden rule 2).
   `vstudio brand show`: no brand → `onboarding.md` first. With a brand, its style is the default (board number
   = the brand's style unless the user picks another), and logo/colors/@/CTA are already known.
2. `vstudio info <video>` → orientation, length, has audio?
3. If there is speech: `vstudio transcribe <video> --language pt -o edit/<name>.words.json` (in the background
   if possible) — you'll need it for cuts and captions, and it tells you what the video is about.
4. `vstudio styles board <video> -o edit/<name>_estilos.png --words edit/<name>.words.json` → an image with
   their own footage in each of the 5 styles (numbered). Look at it yourself first.

## 2. The one message (adapt to what you already know; skip questions you can infer)
Send the board image together with something like:

> Recebi seu vídeo (1min12, vertical, você falando sobre <tema>). Para eu editar do jeito certo, me diga:
>
> **1. Onde vai postar?** (ex.: Reels/TikTok, YouTube, anúncio, LinkedIn)
> **2. Qual a cara que você quer?** Pode responder de um destes jeitos:
>  - escolher um número da imagem acima (é o seu próprio vídeo em 5 estilos);
>  - me mandar um vídeo ou print de alguém cuja edição você gosta;
>  - me dizer o nome de um criador, canal ou marca que é referência pra você.
> **3. Tem algo especial neste vídeo?** (uma oferta, nomes na tela, uma música sua) — se não, tudo bem.
(Logo, cores, @ and call to action come from the saved brand: don't ask again. Board: `vstudio styles board` shows
the generic styles; tell them the brand's colors and logo are applied in the final.)

If they already said where it will be posted or gave a reference, don't ask again. **With a saved brand and the
platform known, skip the board and the questions: go straight to step 4 (confirm the plan in the brand's style).**
Offer the board only if they say they want a different look for this video.

**No speech in the video** (music, b-roll, silent product shots; `transcribe` returns no words): no captions; write
one short hook title from the business context in `marca/MARCA.md` (its tone and audience) and confirm it in the plan.

**No video at all** ("quero um vídeo explicando X", "faz um vídeo com esses dados")? Skip the board of footage:
ask for the content (topic + points, numbers, or a text/link to summarize), the platform and a reference, then
follow `workflows/motion-only.md`. To show the styles, render one still per style of their opening line:
`vstudio motion word-stack --params '{"text":"<their hook>"}' --style editorial --still 2 -o estilo-editorial.png`. If they answer only part,
proceed with sensible defaults and say which ones in one line.

## 3. Turning the answer into a style
| They answered… | Do |
|---|---|
| A number from the board | Use that style id (board order: 1 criador, 2 comercial, 3 editorial, 4 documental, 5 cinema). |
| A video file / screen recording | `vstudio reference <ref> --match <their video> -o edit/look.json` → read `reading` and `suggested_styles`; pick the top style unless the user's goal contradicts it; use `look.json` as the project `look` (the color of the reference applied to their footage). Watch it too: `vstudio sheet <ref>` — note caption placement, title style, pacing. |
| A print / screenshot | Same command (images work): color + suggested style; look at the image for typography and caption style. |
| A creator / channel / brand name | Use what you know about that creator's editing (pacing, captions, color, titles) to choose the closest style and a few overrides; if you don't know them, say so and ask for a print. Never claim to copy their exact identity, logo or assets — you recreate the *feel*. |
| "Tanto faz" / no answer | Vertical talking head → `criador`; horizontal interview → `documental`; product/ad → `comercial`. |
Brand: `"brand": "auto"` in the project (+ `"style": "<id>"` if this video uses another style than the
brand's). The brand's own font files work; the user can update the brand any time (`onboarding.md`).

## 4. Confirm the plan in 3–5 lines, then do it
> Vou fazer assim: estilo **Editorial** (como sua referência: cores contidas, cortes calmos), tirar as pausas,
> legendas em frase no rodapé, seu nome na tela no começo, versão vertical 1080×1920, ~58 s. Te mando uma prévia.

Then follow the matching workflow (`talking-head.md`, `ad-conversion.md`, `documentary.md`…) with
`"style": "<id>"` in the project — the style fills fonts, colors, grade, captions, transitions and sound levels.
Render `--preview`, send the sheet (or the preview file) and ask "posso finalizar ou quer ajustar algo?".

## 5. Adjustments in their words
Map casual feedback to changes without asking for technical detail:
"legenda maior" → `captions.params.size` +20% · "legenda mais pra cima" → `y` −0.06 · "mais rápido" → lower
`max_pause` / shorter clips · "mais cinematográfico" → style `cinema` or look strength +0.2 · "cor mais viva" →
look `natural-pop` or saturation · "sem música" → remove `audio.music` · "tira o efeito" → remove that item.
