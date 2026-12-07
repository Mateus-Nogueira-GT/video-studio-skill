# Prompt de instalação automática / Automatic install prompt

**Jeito mais curto (Claude Code):** cole só esta frase — `Instale e configure a skill de vídeo seguindo o INSTALL.md de
https://github.com/Mateus-Nogueira-GT/video-studio-skill` — o agente segue o [INSTALL.md](INSTALL.md).

Se o seu agente não seguir sozinho, copie o bloco inteiro abaixo e cole no seu agente de IA (Claude Code, Codex, Gemini CLI, Cursor, Copilot,
OpenCode…). Ele instala a skill e verifica tudo, **pedindo sua autorização antes de instalar qualquer programa**.

Copy the whole block below and paste it into your AI agent. It installs the skill and checks everything,
**asking for your permission before installing any program**.

```text
Instale a skill "video-studio-skill" (https://github.com/Mateus-Nogueira-GT/video-studio-skill) para mim.
Eu não sei programar: explique cada passo em linguagem simples, em português.

Regras:
- Peça minha autorização ANTES de instalar qualquer programa ou pacote. Diga o que é, para que serve, o
  tamanho aproximado e se é gratuito.
- Prefira gerenciadores de pacotes (winget no Windows, Homebrew no Mac, apt/dnf/pacman no Linux, pip/uv).
  Não execute você mesmo scripts baixados da internet ("curl ... | bash"). Se o único caminho oficial for um
  script desses (por exemplo, instalar o próprio Homebrew a partir de https://brew.sh), me mostre o comando,
  explique o que ele faz e deixe que EU rode no Terminal (ele pede minha senha).
- Não apague nem altere arquivos meus fora da pasta da skill.

Passos:
1. Descubra meu sistema (Windows, macOS ou Linux) e qual agente você é.
2. Verifique se o Git está instalado. Se não estiver, peça autorização e instale
   (Windows: winget install --id Git.Git -e · macOS: xcode-select --install · Linux: sudo apt install git).
3. Clone o repositório na pasta de skills do agente:
   - Claude Code: ~/.claude/skills/video-studio-skill  (Windows: %USERPROFILE%\.claude\skills\video-studio-skill)
   - Codex, Cursor, GitHub Copilot, OpenCode, Goose, Amp, Gemini CLI e outros: ~/.agents/skills/video-studio-skill
   - Se não souber, use as duas. Se a pasta já existir, apenas atualize com "git pull".
4. Verifique se o Python existe (python3 --version; no Windows: py --version). Se não existir, peça autorização e
   instale (Windows: winget install --id Python.Python.3.12 -e · macOS: brew install python ou python.org ·
   Linux: sudo apt install python3).
5. Rode a instalação guiada da skill: python3 <pasta-da-skill>/scripts/vstudio.py setup
   (no Windows: py <pasta-da-skill>\scripts\vstudio.py setup). Ela lista TUDO o que falta neste computador
   (motor de vídeo ffmpeg, navegador para as animações, transcrição de fala para legendas, fontes), com tamanho e
   licença — só programas gratuitos e de código aberto. Me mostre a lista em linguagem simples e pergunte UMA vez
   se pode instalar. Se eu disser sim, rode o mesmo comando com --yes. Linhas marcadas "FOR THE USER" (que pedem a
   senha do computador) você me mostra para eu colar no Terminal.
6. Rode o teste: python3 <pasta-da-skill>/scripts/vstudio.py selftest
7. Me diga em linguagem simples o que ficou pronto e o que ficou faltando.
   Em seguida, leia <pasta-da-skill>/workflows/onboarding.md e faça o cadastro da minha marca (nome, logo, cores,
   fonte, @, chamada e estilo), salvando na pasta onde estamos. Depois me peça o primeiro vídeo.
8. Se for o Claude Code, lembre-me de que posso precisar rodar /reload-skills ou reiniciar o agente.
```

## English version

```text
Install the "video-studio-skill" skill (https://github.com/Mateus-Nogueira-GT/video-studio-skill) for me.
I'm not a programmer: explain each step in plain English.

Rules:
- Ask for my permission BEFORE installing any program or package. Say what it is, what it's for, its size and
  whether it's free.
- Prefer package managers (winget, Homebrew, apt/dnf/pacman, pip/uv). Don't run downloaded scripts yourself
  ("curl ... | bash"). If the only official route is such a script (e.g. installing Homebrew from https://brew.sh),
  show me the command, explain it, and let ME run it in the Terminal.
- Don't delete or change my files outside the skill folder.

Steps:
1. Detect my operating system (Windows, macOS or Linux) and which agent you are.
2. Check that Git is installed; if not, ask and install it (Windows: winget install --id Git.Git -e ·
   macOS: xcode-select --install · Linux: sudo apt install git).
3. Clone the repository into the agent's skills folder:
   - Claude Code: ~/.claude/skills/video-studio-skill (Windows: %USERPROFILE%\.claude\skills\video-studio-skill)
   - Codex, Cursor, GitHub Copilot, OpenCode, Goose, Amp, Gemini CLI and others: ~/.agents/skills/video-studio-skill
   - If unsure, use both. If the folder exists, just "git pull".
4. Check Python exists (python3 --version; Windows: py --version); if not, ask and install it (Windows: winget install
   --id Python.Python.3.12 -e · macOS: brew install python or python.org · Linux: sudo apt install python3).
5. Run the guided setup: python3 <skill-folder>/scripts/vstudio.py setup (Windows: py ...\vstudio.py setup). It lists
   EVERYTHING missing on this computer (ffmpeg, a browser for animations, speech-to-text for captions, fonts) with
   size and license — free, open-source software only. Explain the list to me and ask ONCE; if I agree, run it again
   with --yes. Show me any line marked "FOR THE USER" (it needs my computer password) so I can paste it myself.
6. Run the test: python3 <skill-folder>/scripts/vstudio.py selftest
7. Tell me in plain words what is ready and what is missing. Then read <skill-folder>/workflows/onboarding.md and
   register my brand (name, logo, colors, font, @, call to action, style) in this folder; then ask for my first video.
8. If you are Claude Code, remind me I may need to run /reload-skills or restart.
```
