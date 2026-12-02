# 🎬 Video Studio Skill

**Um estúdio de edição de vídeo e motion design para o seu agente de IA.**
Você pede em português normal ("coloca legendas dinâmicas", "transforma isso num anúncio") e o agente
(Claude Code, Codex, Gemini CLI, Cursor, Copilot, OpenCode…) edita, renderiza, confere e entrega o vídeo pronto.

[English version](README.en.md) · [Instalação automática](INSTALL_PROMPT.md) · [Biblioteca de efeitos](catalog/LIBRARY.md) · [Catálogo de 284 ferramentas](catalog/TOOLS.md)

- ✅ **Gratuito e local**: tudo roda no seu computador. Seus vídeos não são enviados para nenhum servidor.
- ✅ **Sem saber programar**: você conversa; a parte técnica fica com o agente.
- ✅ **Windows, macOS e Linux**.
- ✅ **Código 100% original e licença MIT**: efeitos, transições, cores, sons e animações foram escritos para
  este projeto. Pode usar em trabalhos comerciais.

---

## O que ela faz

| Você pede… | O agente faz |
|---|---|
| "Adicione legendas dinâmicas no estilo dos grandes criadores" | Transcreve a fala, cria legendas palavra por palavra animadas (10 estilos) e um arquivo `.srt` |
| "Edite este vídeo no estilo de um documentário" | Cor cinematográfica, granulação, títulos de capítulo, nomes na tela (lower thirds), legendas elegantes, música por baixo da voz |
| "Transforme este vídeo em um anúncio de alta conversão" | Gancho nos 3 primeiros segundos, cortes rápidos, legendas, selo de oferta, chamada para ação, versões 9:16 e 4:5 |
| "Crie uma animação profissional para minha marca" | Revelação de logo, tipografia cinética, encerramento — sem precisar de filmagem |
| "Crie uma apresentação de produto com motion graphics" | Cenas de produto com destaques, cards de recursos, números animados, comparação, preço e CTA |
| "Adicione transições cinematográficas e efeitos sonoros" | Transições com intenção (whip, zoom, flash, glitch…) com o som certo em cada uma |
| "Tira as pausas e melhora o áudio" | Corte de silêncios, redução de ruído, voz mais presente, volume no padrão das redes |
| "Faz uma versão vertical / quadrada / menor para o WhatsApp" | Reenquadra, comprime para caber no limite, gera GIF |

**Na biblioteca:** 38 efeitos · 29 transições · 18 looks de cor · 10 estilos de legenda · 20 efeitos sonoros
· 30 animações de motion graphics (16 sobreposições + 14 cenas) · 12 formatos de exportação. Veja tudo em [catalog/LIBRARY.md](catalog/LIBRARY.md).

## Como funciona (em 30 segundos)

```
Você: "coloca legendas e uma música calma"
  │
  ▼
Agente lê o SKILL.md → escolhe o roteiro certo (workflows/) → monta um "projeto" (lista de cortes em JSON)
  │
  ▼
Motor da skill (scripts/vstudio.py):  ffmpeg (corta, cor, efeitos, áudio)  +  navegador Chrome/Edge
                                      invisível (desenha legendas e animações quadro a quadro)
  │
  ▼
O agente olha uma "folha de contato" do resultado, corrige se preciso e te entrega o arquivo final.
```
O agente só carrega o que precisa para cada pedido (arquitetura modular), então ele continua rápido.

---

## Instalação

### Opção 1 — Deixe o agente instalar (recomendado para quem não programa)
1. Abra seu agente (por exemplo, o Claude Code).
2. Copie o prompt de [INSTALL_PROMPT.md](INSTALL_PROMPT.md) e cole na conversa.
3. Responda "sim" quando ele pedir autorização para instalar cada programa. Pronto.

### Opção 2 — Um comando, conforme o seu agente
| Agente | Comando |
|---|---|
| **Claude Code** | `git clone https://github.com/Mateus-Nogueira-GT/video-studio-skill ~/.claude/skills/video-studio-skill` |
| Claude Code (como plugin) | dentro do Claude Code: `/plugin marketplace add Mateus-Nogueira-GT/video-studio-skill` e depois `/plugin install video-studio@video-studio-marketplace` |
| **Codex**, Cursor, GitHub Copilot, OpenCode, Goose, Amp | `git clone https://github.com/Mateus-Nogueira-GT/video-studio-skill ~/.agents/skills/video-studio-skill` |
| **Gemini CLI** | `gemini skills install https://github.com/Mateus-Nogueira-GT/video-studio-skill` |
| Vários agentes de uma vez (precisa Node 22+) | `npx skills add Mateus-Nogueira-GT/video-studio-skill` |
| Claude.ai / app Claude (chat) | Baixe o `video-studio-skill.zip` da página de *Releases* → Configurações → Personalizar → Skills → Enviar. Obs.: no chat, o ambiente na nuvem pode não ter ffmpeg/navegador; a experiência completa é no Claude Code ou nos agentes locais |
| Aider (sem suporte a skills) | `aider --read ~/caminho/video-studio-skill/SKILL.md` |

No **Windows**, troque `~` por `%USERPROFILE%` (Prompt de Comando) ou `$HOME` (PowerShell). Depois de clonar,
você também pode rodar o instalador: `bash install/install.sh` (Mac/Linux) ou
`powershell -ExecutionPolicy Bypass -File install\install.ps1` (Windows). Eles não instalam programas do
sistema; só colocam a skill no lugar certo e rodam o diagnóstico.

### Opção 3 — Passo a passo manual por sistema

<details><summary><b>Windows 10/11</b></summary>

1. Abra o **PowerShell** (menu Iniciar → digite "PowerShell").
2. Instale o que falta (cada linha é um programa gratuito):
   ```powershell
   winget install --id Git.Git -e
   winget install --id Python.Python.3.12 -e
   winget install --id Gyan.FFmpeg -e
   ```
   **Feche e abra o PowerShell de novo** (para ele "enxergar" os programas novos).
3. Baixe a skill: `git clone https://github.com/Mateus-Nogueira-GT/video-studio-skill $HOME\.claude\skills\video-studio-skill`
4. Teste: `py $HOME\.claude\skills\video-studio-skill\scripts\vstudio.py doctor`
5. O Microsoft Edge (já vem no Windows) é usado para animações e legendas.
</details>

<details><summary><b>macOS</b></summary>

1. Abra o **Terminal** (Cmd+Espaço → "Terminal").
2. Se não tiver o Homebrew, instale seguindo https://brew.sh. Depois:
   ```bash
   brew install ffmpeg python git
   ```
3. Baixe a skill: `git clone https://github.com/Mateus-Nogueira-GT/video-studio-skill ~/.claude/skills/video-studio-skill`
4. Teste: `python3 ~/.claude/skills/video-studio-skill/scripts/vstudio.py doctor`
5. Tenha o Google Chrome instalado (usado de forma invisível para desenhar animações e legendas).
</details>

<details><summary><b>Linux (Ubuntu/Debian)</b></summary>

```bash
sudo apt update && sudo apt install -y ffmpeg python3 git chromium
git clone https://github.com/Mateus-Nogueira-GT/video-studio-skill ~/.claude/skills/video-studio-skill
python3 ~/.claude/skills/video-studio-skill/scripts/vstudio.py doctor
```
Fedora: `sudo dnf install ffmpeg-free python3 git chromium` · Arch: `sudo pacman -S ffmpeg python git chromium`.
</details>

### Dependências — o que é cada uma

| Programa | Para quê | Obrigatório? | Custo |
|---|---|---|---|
| Python 3.9+ | Roda o motor da skill (sem pacotes extras) | Sim | Grátis |
| ffmpeg | Corta, aplica cor/efeitos, mistura áudio, exporta | Sim | Grátis |
| Chrome, Edge ou Chromium | Desenha motion graphics e legendas animadas | Para animações e legendas | Grátis |
| Transcrição (Whisper) | Entende a fala para criar legendas e achar trechos | Para legendas automáticas | Grátis, local |
| Fontes OFL | Tipografia mais bonita (Montserrat, Anton, Inter…) | Não | Grátis (`vstudio fonts install`) |

**Transcrição (legendas automáticas)** — escolha uma (o agente pode instalar para você):
- Mais simples em qualquer sistema: instale o [uv](https://docs.astral.sh/uv/getting-started/installation/) e rode
  `uv tool install --python 3.12 whisper-ctranslate2`.
- Mac: `brew install whisper-cpp` e depois `python3 scripts/vstudio.py models get small`.
- Quem já usa Python 3.9–3.13: `python3 -m pip install faster-whisper`.

Confira tudo a qualquer momento com **`python3 scripts/vstudio.py doctor`** e faça um teste completo com
**`python3 scripts/vstudio.py selftest`**.

---

## Como usar

Converse normalmente com seu agente e diga **onde está o vídeo** (arraste o arquivo para a conversa ou cole o
caminho). Exemplos para copiar e colar:

**Legendas**
- `Adicione legendas dinâmicas no estilo dos grandes criadores no vídeo ~/Desktop/video.mp4. Destaque as palavras em amarelo.`
- `Coloque legendas discretas e elegantes neste vídeo de entrevista e me entregue também o arquivo .srt.`

**Edição completa**
- `Edite este vídeo no estilo de um documentário: cor cinematográfica, nomes das pessoas na tela e uma música calma por baixo. Os entrevistados são Ana Souza (bióloga) e João Lima (pescador).`
- `Tire todas as pausas e os "é..." deste vídeo, melhore o áudio, coloque zooms nas partes importantes e legendas. Formato vertical para Reels.`
- `Corte este podcast de 1 hora em 5 vídeos curtos verticais com os melhores momentos, cada um com um título chamativo no começo.`

**Anúncios e vendas**
- `Transforme este vídeo em um anúncio de alta conversão para Instagram. A oferta é 30% de desconto até domingo e a chamada é "Link na bio". Gere as versões 9:16 e 4:5.`
- `Crie um vídeo de 20 segundos para o lançamento do meu curso com contagem regressiva, selo de preço (de R$ 497 por R$ 297) e chamada para ação.`

**Marca e motion design**
- `Crie uma animação profissional para minha marca. O logo está em ~/Desktop/logo.png, as cores são #0F172A e #F97316 e o slogan é "Café que acorda ideias".`
- `Crie uma apresentação de produto com motion graphics para meu app de finanças usando estas 4 capturas de tela. Destaque: controle de gastos, metas, relatórios.`
- `Faça uma vinheta de abertura de 5 segundos para meu canal do YouTube.`

**Transições, efeitos e som**
- `Adicione transições cinematográficas e efeitos sonoros entre estas 8 cenas da minha viagem, cortando na batida desta música.`
- `Deixe este vídeo com cara de fita VHS dos anos 90.`
- `Faça uma montagem com estas 20 fotos do aniversário, com movimento suave, música e um título no começo.`

**Formatos e utilidades**
- `Faça uma versão vertical deste vídeo horizontal sem cortar ninguém.`
- `Comprima este vídeo para caber no WhatsApp (16 MB).` · `Transforme estes 4 segundos em GIF.`

> Dica: você pode pedir ajustes depois ("legenda maior", "tira a música", "mais rápido no começo"). O agente
> guarda o projeto e refaz só o necessário.

---

## O que vem dentro

```
SKILL.md                ← ponto de entrada que o agente lê primeiro (curto, aponta para o resto)
workflows/              ← 13 roteiros de edição (documentário, anúncio, legendas, marca, produto, shorts…)
library/
  effects/              ← 38 efeitos (zoom, tremor, glitch, granulação, luz, VHS, censura…)
  transitions/          ← 29 transições (whip, zoom, flash, glitch, íris, cortina…)
  looks/                ← 18 looks de cor (LUTs geradas: teal & orange, filme quente, noir…)
  captions/             ← 10 estilos de legenda animada
  sfx/                  ← 20 efeitos sonoros sintetizados (whoosh, impacto, pop, riser…)
  motion/               ← animações em HTML/CSS (lower third, títulos, CTA, logo, produto, números…)
  presets/              ← formatos de exportação (Reels/TikTok/Shorts, YouTube, feed, WhatsApp…)
scripts/vstudio.py      ← o motor (Python puro + ffmpeg + navegador)
references/             ← conhecimento técnico sob demanda (formato de projeto, plataformas, receitas
                          avançadas de ffmpeg, regras de edição, outros motores, licenças, erros)
examples/               ← projetos prontos para copiar e prompts de exemplo
catalog/                ← LIBRARY.md (tudo da biblioteca) e TOOLS.md (284 ferramentas pesquisadas)
tests/                  ← testes que renderizam todos os itens da biblioteca
```

## Ferramentas pesquisadas

O [catálogo](catalog/TOOLS.md) reúne **284 projetos verificados** (estrelas, licença, última atualização, custo,
local x API, cuidados de licença) em 23 categorias — dos gigantes (ffmpeg, Remotion, HyperFrames, Motion Canvas,
Manim, Blender, Whisper) a **103 joias pouco conhecidas** (💎), por exemplo:

| Joia | Para quê |
|---|---|
| [whisper-ctranslate2](https://github.com/Softcatala/whisper-ctranslate2) | Transcrição com tempo por palavra, instalável isolada com `uv` |
| [ab-av1](https://github.com/alexheretic/ab-av1) | Acha a menor compressão que mantém a qualidade (VMAF) |
| [kokoro-onnx](https://github.com/thewh1teagle/kokoro-onnx) | Narração local com vozes em português, sem PyTorch |
| [ctc-forced-aligner](https://github.com/MahmoudAshraf97/ctc-forced-aligner) | Alinha um roteiro conhecido ao áudio (legendas perfeitas) |
| [glsl-blend](https://github.com/jamieowen/glsl-blend) · [glitch-canvas](https://github.com/snorpey/glitch-canvas) | Modos de mesclagem e glitch determinístico para motion graphics |
| [ZzFX](https://github.com/KilledByAPixel/ZzFX) | Efeitos sonoros paramétricos em uma linha |
| [TransNetV2](https://github.com/soCzech/TransNetV2) | Detecção de cortes por rede neural |
| [clipsai](https://github.com/ClipsAI/clipsai) | Encontra trechos e reenquadra para 9:16 seguindo quem fala |

O agente consulta o catálogo quando um pedido vai além do motor embutido (vídeo gerado por IA, voz sintética,
3D…) e sempre informa licença e custo antes. A pesquisa original (com fontes) foi feita em nov–dez/2026;
`python3 scripts/build_catalog.py --verify` atualiza os dados do GitHub.

## Grátis x pago x API

Tudo o que a skill faz sozinha é **grátis e local**. Algumas ferramentas opcionais do catálogo são serviços
online: **com chave de API gratuita** (ex.: Pexels para vídeos de banco de imagens), **freemium** ou **pagas**
(ex.: geração de vídeo por IA, vozes ElevenLabs). O agente é instruído a **avisar e pedir autorização** antes de
usar qualquer coisa paga ou que envie seus arquivos para a internet.

**Música:** músicas comerciais (de rádio/streaming) têm direitos autorais e as redes podem silenciar o vídeo.
Use músicas suas, licenciadas ou de bibliotecas livres. Os efeitos sonoros da skill são 100% livres.

## Erros mais comuns

| Problema | Solução |
|---|---|
| "ffmpeg was not found" | Instale o ffmpeg (Windows: `winget install --id Gyan.FFmpeg -e` e **reabra o terminal**; Mac: `brew install ffmpeg`; Linux: `sudo apt install ffmpeg`) |
| "python3 não é reconhecido" (Windows) | No Windows use `py` no lugar de `python3`. Instale com `winget install --id Python.Python.3.12 -e` |
| O agente não encontra a skill | Confira se a pasta é `~/.claude/skills/video-studio-skill` (Claude Code) ou `~/.agents/skills/video-studio-skill` (outros) e reinicie o agente (no Claude Code: `/reload-skills`) |
| "No Chromium-based browser found" | Instale o Google Chrome (no Windows o Edge já funciona) |
| "No speech-to-text engine" | Instale a transcrição (seção Dependências) — só é necessária para legendas automáticas |
| Legenda com palavra errada | Peça: "corrija X para Y nas legendas". O agente usa um dicionário de correções e não precisa transcrever de novo |
| Vídeo do iPhone fica "lavado" | É HDR. Peça: "converta para SDR antes de editar" |
| Renderização lenta | Peça uma "prévia rápida" primeiro; o motor faz rascunhos em baixa resolução |

Lista completa: [references/troubleshooting.md](references/troubleshooting.md). Diagnóstico: `python3 scripts/vstudio.py doctor`.

## Status dos testes

- **macOS (Apple Silicon), Python 3.14, ffmpeg 9 — testado de ponta a ponta:** `tests/smoke.py --full` renderiza
  cada efeito, transição, look, estilo de legenda, som e animação da biblioteca (128 renders), roda todos os
  comandos rápidos e os 8 projetos de `examples/`. Transcrição testada com whisper-ctranslate2 e whisper.cpp.
- **Teste com agentes "do zero":** dois agentes novos, sem nenhuma explicação além da skill, receberam pedidos
  reais ("legendas dinâmicas + tirar pausas para o Reels" e "animação da minha marca em 16:9 e vertical") e
  entregaram os vídeos em ~8 minutos cada; os pontos de atrito que eles relataram foram corrigidos.
- **Instalação verificada** com o repositório público: `git clone`, `npx skills add` (Claude Code + Codex),
  plugin do Claude Code (`/plugin marketplace add` + `/plugin install`) e `gemini skills install`.
- **Windows e Linux:** testados automaticamente no GitHub Actions a cada mudança (veja o selo/aba *Actions*).
  Se algo falhar no seu sistema, abra uma *issue* com a saída do `doctor`.

## Contribuindo

Novos efeitos, transições, looks, sons, animações e roteiros são arquivos de dados — veja
[CONTRIBUTING.md](CONTRIBUTING.md) e [references/extending.md](references/extending.md).

## Licença

MIT — veja [LICENSE](LICENSE) e [THIRD_PARTY.md](THIRD_PARTY.md).
