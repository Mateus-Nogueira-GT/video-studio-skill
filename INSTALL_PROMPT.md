# Prompt de instalação automática / Automatic install prompt

Copie o bloco inteiro abaixo e cole no seu agente de IA (Claude Code, Codex, Gemini CLI, Cursor, Copilot,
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
4. Rode o diagnóstico: python3 <pasta-da-skill>/scripts/vstudio.py doctor
   (no Windows: py <pasta-da-skill>\scripts\vstudio.py doctor).
   Se o Python não existir, peça autorização e instale (Windows: winget install --id Python.Python.3.12 -e ·
   macOS: brew install python ou python.org · Linux: sudo apt install python3).
5. Para cada item MISSING (obrigatório) ou "optional" do diagnóstico, me explique o que ele libera e peça
   autorização para instalar usando exatamente o comando "how to fix" mostrado. Itens:
   - ffmpeg (obrigatório: é o motor de vídeo);
   - um navegador Chrome/Edge/Chromium (motion graphics e legendas animadas; no Windows o Edge já serve);
   - transcrição de fala (legendas automáticas) — recomendado: instalar o "uv" (Mac: brew install uv ·
     Windows: winget install --id astral-sh.uv -e · Linux: python3 -m pip install --user uv) e depois
     "uv tool install --python 3.12 whisper-ctranslate2"; alternativas: pip install faster-whisper ou whisper.cpp;
   - fontes gratuitas: python3 scripts/vstudio.py fonts install.
6. Rode o diagnóstico de novo e depois o teste: python3 <pasta-da-skill>/scripts/vstudio.py selftest
7. Me diga em linguagem simples o que ficou pronto, o que ficou faltando e me dê 3 exemplos de pedidos
   que eu já posso fazer (por exemplo: "Edita esse vídeo pra mim" mandando o arquivo — você vai me perguntar a
   referência de estilo — ou "Adicione legendas dinâmicas no vídeo da minha Área de Trabalho").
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
4. Run the health check: python3 <skill-folder>/scripts/vstudio.py doctor (Windows: py <skill-folder>\scripts\vstudio.py doctor).
   If Python is missing, ask and install it (Windows: winget install --id Python.Python.3.12 -e · macOS: brew install
   python or python.org · Linux: sudo apt install python3).
5. For each MISSING or "optional" item, explain what it unlocks and ask permission to install it with the exact
   "how to fix" command shown (ffmpeg — required; Chrome/Edge/Chromium — motion graphics and animated captions;
   speech-to-text — recommended: install "uv" (Mac: brew install uv · Windows: winget install --id astral-sh.uv -e
   · Linux: python3 -m pip install --user uv) then "uv tool install --python 3.12 whisper-ctranslate2";
   free fonts — python3 scripts/vstudio.py fonts install).
6. Run the health check again, then the test: python3 <skill-folder>/scripts/vstudio.py selftest
7. Tell me in plain words what is ready, what is missing, and give me 3 example requests I can make now.
8. If you are Claude Code, remind me I may need to run /reload-skills or restart.
```
