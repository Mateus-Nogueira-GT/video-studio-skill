# Installing this skill (instructions for the AI agent)

You are an AI agent (Claude Code) and the user asked you to install this skill, probably by pasting this
repository's link. The user is a complete beginner. Speak plain Portuguese (or their language), explain each step
in one short sentence, and never ask them to type commands except where marked "o usuário cola".

## 1. Tell the user what will happen (one message)
> Vou instalar a skill de edição de vídeo. São 3 etapas: (1) baixar a skill, (2) instalar os programas grátis que
> ela usa — vou te mostrar a lista e pedir um "sim" — e (3) cadastrar sua marca, para os vídeos saírem com a sua cara.

## 2. Get the skill
- Check git: `git --version`. Missing → ask, then install (macOS: `xcode-select --install`, which opens a
  window the user clicks; Windows: `winget install --id Git.Git -e`; Linux: `sudo apt install git`, o usuário cola).
- Clone (or update if the folder exists):
  `git clone https://github.com/Mateus-Nogueira-GT/video-studio-skill ~/.claude/skills/video-studio-skill`
  (Windows: `%USERPROFILE%\.claude\skills\video-studio-skill`; existing folder: `git -C <folder> pull`).
  Below, `SKILL_DIR` is that folder.

## 3. Install the programs with ONE consent
- Python: `python3 --version` (Windows: `py --version`). Missing → ask and install (macOS: `brew install python`;
  Windows: `winget install --id Python.Python.3.12 -e`; Linux: `sudo apt install python3`).
- `python3 SKILL_DIR/scripts/vstudio.py setup` → it lists everything missing (free, open-source only) with size
  and purpose. Explain the list in plain words and ask once:
  > Para editar, preciso instalar estes programas gratuitos: (lista simples, ex.: "ffmpeg — o motor que corta e
  > exporta o vídeo, ~80 MB"). Posso instalar tudo?
- Yes → `python3 SKILL_DIR/scripts/vstudio.py setup --yes`. Lines it prints as "FOR THE USER" need the computer
  password: show each one and ask the user to paste it in the chat with `!` in front (e.g. `! sudo apt install ffmpeg`)
  or in the Terminal. Homebrew missing on a Mac: show the command from https://brew.sh and let the user run it.
- Quick check: `python3 SKILL_DIR/scripts/vstudio.py doctor`. Tell the user in one line what is ready.

## 4. Register the brand right away
Don't wait for a restart: read `SKILL_DIR/workflows/onboarding.md` now and start it with its first message. The
brand is saved in the folder Claude Code is open in — your starting working directory, NOT `SKILL_DIR`
(`marca/MARCA.md` + a line in that folder's `CLAUDE.md`); pass it as `--dir`.

## 5. Then ask for the first video
The onboarding ends by asking for the first video. From then on the skill (`SKILL_DIR/SKILL.md`) guides the work.
If the agent doesn't list the skill yet, it still works: read `SKILL_DIR/SKILL.md` directly. Tell the user that in
future conversations they just open Claude Code in the same folder and send the video.
