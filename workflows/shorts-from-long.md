# Workflow: long video / podcast → short vertical clips

**Style:** criador. Start from the user's reference if they gave one (`briefing.md`).

**Goal:** 3–10 standalone vertical clips (20–60 s) with hooks, captions and a CTA.

## Steps
1. `vstudio transcribe long.mp4 --language pt --model small` → `long.words.json` + `long.srt`.
2. Read the transcript (the .srt is easiest) and pick moments that work **alone**: a strong opening sentence,
   one idea, a payoff (story, surprising fact, strong opinion, practical tip). Note start/end times. Prefer
   starting on the hook sentence and ending right after the payoff. Propose the list to the user with titles
   and timestamps; let them choose (or pick the best 3 if they said "do it all").
3. For each clip write a project (copy `examples/projects/podcast-short.json`):
   - one or more `src` clips with `in`/`out` (you can stitch non-contiguous parts to remove tangents);
   - `output.preset: "reels"`, `"fit": "cover"`, `focus_x` toward the speaker (two people side by side:
     make separate clips focusing each speaker as they talk, using `focus_x` 0.25 / 0.75), or `"fit": "blur"`
     when both must be visible;
   - `headline` overlay (0–3 s) with the hook as text; captions `bold-pop` with `"source": "auto"`;
   - `punch-zoom` on 1–3 key words; `cta-end` overlay in the last 3 s (e.g. "Episódio completo no link");
   - `audio.enhance_voice: true`.
4. Render each with `--preview` first if many; sheet; final. Name files by title (`01-titulo.mp4`).

## Tips
- Remove silences inside clips too (`vstudio silences` on the source range, or `cut-silence` on an exported trim).
- Keep each clip ≤ 60 s for maximum reach (Shorts allows up to 3 min; check `references/platforms.md`).
- Automatic highlight detection (AI): optional tools in `catalog/TOOLS.md` (category ai-editing).
