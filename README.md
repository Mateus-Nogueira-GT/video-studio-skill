# Video Studio Skill

Edição de vídeo e motion design para o seu agente de IA (Claude Code, Codex, Gemini CLI, Cursor, Copilot,
OpenCode). Você manda o vídeo, mostra uma referência do que gosta, e o agente entrega o vídeo editado.

Roda no seu computador, de graça, sem enviar seus arquivos para lugar nenhum. Funciona no Windows, macOS e
Linux. Código original sob licença MIT.

> **Para a IA que está instalando esta skill:** siga [INSTALL.md](INSTALL.md).

## Comece aqui (3 passos)

1. **Abra o Claude Code** no seu computador e escolha uma pasta para os seus vídeos (por exemplo, "Meus vídeos").
2. **Copie a frase abaixo e cole na conversa:**

   ```
   Instale e configure a skill de vídeo seguindo o INSTALL.md de https://github.com/Mateus-Nogueira-GT/video-studio-skill
   ```

3. **Responda o que ele perguntar.** Ele mostra a lista de programas grátis e pede um "sim". Depois faz 4
   perguntas rápidas sobre o seu negócio: nome, logo, cores, fonte, seu @ e o estilo. Salva tudo e pede o seu
   primeiro vídeo. Nas próximas vezes, é só abrir o Claude Code na mesma pasta e mandar o vídeo.

[English](README.en.md) · [Instalação automática](INSTALL_PROMPT.md) · [Estilos](references/styles.md) · [Biblioteca](catalog/LIBRARY.md) · [Ferramentas pesquisadas](catalog/TOOLS.md)

## Como é usar

0. **Na primeira vez, o agente cadastra a sua marca** (nome, o que você faz, logo, cores, fonte, @, chamada e
   estilo) num arquivo `marca/MARCA.md` da sua pasta. Todo vídeo usa isso sozinho, e você não precisa repetir.
1. **Você manda o vídeo** e escreve algo simples, como "edita esse vídeo pra mim".
2. **O agente analisa sozinho** (duração, formato, o que é falado) e responde com uma única pergunta, junto de
   uma imagem com **o seu próprio vídeo em 5 estilos**:

   > Onde vai postar? E qual a cara que você quer? Escolha um número da imagem, me mande um vídeo ou print
   > de uma edição que você gosta, ou me diga o nome de um criador que é referência pra você.

3. **Você responde em uma linha** ("o 3", ou manda um print, ou "igual ao canal X").
4. **O agente edita com aquele estilo**: corta pausas, ajusta a cor (se você mandou referência, ele mede a cor
   e o ritmo dela e aproxima o seu vídeo), coloca legendas, títulos e nomes na tela com a tipografia do estilo,
   mistura música e sons, e mostra uma prévia antes de finalizar.
5. **Ajustes em palavras normais**: "legenda maior", "mais rápido no começo", "tira a música".

## Os 5 estilos

Cada estilo é uma direção de arte completa: fontes, cores, cor da imagem, legenda, títulos, transições,
sons e ritmo. As peças combinam entre si porque saem do mesmo estilo.

| | Estilo | Para quê |
|---|---|---|
| 1 | Criador | Reels, TikTok e Shorts com alguém falando: cortes justos, legendas grandes e limpas, zoom só na ênfase |
| 2 | Comercial limpo | Anúncios, produto, lançamentos: imagem clara, tipografia firme, cor da marca como acento |
| 3 | Editorial | Marcas premium, design, opinião: tipografia em serifa, papel off-white, um acento vermelho, muito respiro |
| 4 | Documental | Entrevistas e histórias: imagem natural com granulação, títulos em serifa, legendas discretas |
| 5 | Cinema | Viagem, casamento, filmes de marca: cor de cinema, barras, títulos espaçados, fusões lentas |

Também dá para pedir coisas pontuais sem estilo nenhum: "coloca legendas", "tira as pausas", "faz uma versão
vertical", "comprime para o WhatsApp".

## Vídeos sem rosto

Não precisa aparecer nem ter vídeo gravado. Peça "faz um vídeo explicando juros compostos", "transforma esses
dados em vídeo" ou "um Top 5 de apps grátis", e o agente monta tudo com animações no estilo escolhido:

- **texto animado**: palavras empilhadas, letras caindo no lugar, citação revelada palavra por palavra, "Top 5",
  código sendo digitado;
- **dados**: barras, linhas, pizza, linha do tempo, anel de porcentagem, antes e depois (números no formato
  brasileiro, 1.234,5);
- **ícones e formas**: 2.500 ícones que se desenham na tela (busca por palavra em português: "dinheiro",
  "foguete"), formas que viram outras, seu logo em SVG sendo desenhado e animações Lottie;
- **traço à mão**: círculo, seta e sublinhado de caneta por cima do vídeo, diagramas, passo a passo e fórmulas;
- **fundos e 3D**: fundos vivos feitos na placa de vídeo, confete, poeira e faíscas, print do seu app num cartão
  3D e título em 3D;
- **42 transições feitas na placa de vídeo**: tinta, aquarela, queima de filme, chicote, VHS e outras.

O agente não gera voz por inteligência artificial, porque soa artificial. Se quiser narração, grave no celular e
mande o áudio: a música abaixa sozinha quando você fala. Ou o agente indica ferramentas externas e diz quais são
grátis e quais são pagas.

## Como funciona por dentro

O `SKILL.md` é curto e manda o agente para um roteiro (`workflows/`) conforme o pedido. O agente monta um
projeto (uma lista de cortes em JSON) e renderiza com `scripts/vstudio.py`, um motor em Python sem dependências
que usa o **ffmpeg** (cortes, cor, áudio, exportação) e o **Chrome ou Edge** que você já tem, em modo
invisível, para desenhar legendas e animações quadro a quadro. Antes de entregar, o agente olha os quadros do
resultado e corrige o que estiver errado.

## Instalação

### Opção 1 — Deixe o agente instalar (recomendado para quem não programa)
1. Abra seu agente (por exemplo, o Claude Code).
2. Copie o prompt de [INSTALL_PROMPT.md](INSTALL_PROMPT.md) e cole na conversa.
3. Ele mostra **uma lista** com tudo o que falta no seu computador: o que é, para que serve, o tamanho e a
   licença. São só programas gratuitos e de código aberto. Responda "sim" uma vez e ele instala tudo e testa.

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
| Fontes (licença OFL) | A tipografia de cada estilo; baixadas sozinhas no primeiro uso | Automático | Grátis |

**Transcrição (legendas automáticas)** — escolha uma (o agente pode instalar para você):
- Mais simples em qualquer sistema: instale o [uv](https://docs.astral.sh/uv/getting-started/installation/) e rode
  `uv tool install --python 3.12 whisper-ctranslate2`.
- Mac: `brew install whisper-cpp` e depois `python3 scripts/vstudio.py models get small`.
- Quem já usa Python 3.9–3.13: `python3 -m pip install faster-whisper`.

**Jeito mais fácil:** `python3 scripts/vstudio.py setup` mostra a lista do que falta no seu computador (só
programas grátis e abertos) e `python3 scripts/vstudio.py setup --yes` instala tudo de uma vez.

Confira tudo a qualquer momento com **`python3 scripts/vstudio.py doctor`** e faça um teste completo com
**`python3 scripts/vstudio.py selftest`**.

---

## Como usar

Converse normalmente com seu agente e diga **onde está o vídeo** (arraste o arquivo para a conversa ou cole o
caminho). O mais simples de todos:

- `Edita esse vídeo pra mim: ~/Desktop/video.mp4` — o agente faz as perguntas certas e mostra os estilos.
- `Edita esse vídeo no estilo deste aqui: ~/Desktop/video.mp4, referência ~/Desktop/referencia.mp4`

Pedidos mais específicos, para copiar e colar:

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

**Vídeos sem rosto**
- `Faz um vídeo vertical de 30 segundos explicando juros compostos, estilo editorial, sem aparecer ninguém.`
- `Transforma estes resultados da pesquisa em um vídeo com gráficos para o LinkedIn: ...`
- `Faz um Top 5 de ferramentas grátis de edição, com música animada e confete no final.`
- `Coloca um círculo desenhado à mão em volta do botão "Comprar" aos 12 segundos desta gravação de tela.`

**Formatos e utilidades**
- `Faça uma versão vertical deste vídeo horizontal sem cortar ninguém.`
- `Comprima este vídeo para caber no WhatsApp (16 MB).` · `Transforme estes 4 segundos em GIF.`

> Dica: você pode pedir ajustes depois ("legenda maior", "tira a música", "mais rápido no começo"). O agente
> guarda o projeto e refaz só o necessário.

---

## O que vem dentro

```
SKILL.md                ← ponto de entrada que o agente lê primeiro (curto, aponta para o resto)
workflows/              ← 15 roteiros (briefing com referência, documentário, anúncio, legendas, marca, produto…)
library/
  styles/               ← 5 estilos completos (criador, comercial, editorial, documental, cinema)
  effects/              ← 38 efeitos (zoom, tremor, glitch, granulação, luz, VHS, censura…)
  transitions/          ← 71 transições: 29 do ffmpeg + 42 feitas na placa de vídeo (gl-transitions)
  looks/                ← 18 looks de cor (LUTs geradas: teal & orange, filme quente, noir…)
  captions/             ← 10 estilos de legenda animada
  sfx/                  ← 20 efeitos sonoros sintetizados (whoosh, impacto, pop, riser…)
  motion/               ← 54 animações (títulos, gráficos, ícones, traço à mão, 3D, Lottie, CTA, logo…)
    _vendor/            ← bibliotecas abertas embutidas: anime.js, d3, Lottie, rough.js, flubber, three.js, KaTeX
  icons/                ← 2.506 ícones Lucide (ISC)
  presets/              ← formatos de exportação (Reels/TikTok/Shorts, YouTube, feed, WhatsApp…)
scripts/vstudio.py      ← o motor (Python puro + ffmpeg + navegador)
references/             ← conhecimento técnico sob demanda (formato de projeto, plataformas, receitas
                          avançadas de ffmpeg, regras de edição, outros motores, licenças, erros)
examples/               ← projetos prontos para copiar e prompts de exemplo
catalog/                ← LIBRARY.md (tudo da biblioteca) e TOOLS.md (302 ferramentas pesquisadas)
tests/                  ← testes que renderizam todos os itens da biblioteca
```

## Ferramentas pesquisadas

O [catálogo](catalog/TOOLS.md) reúne **302 projetos verificados** (estrelas, licença, última atualização, custo,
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
  cada efeito, transição, look, estilo de legenda, som e animação da biblioteca (194 renders, incluindo as 24 animações novas e as 42 transições na placa de vídeo), roda todos os
  comandos rápidos e os 11 projetos de `examples/`. Transcrição testada com whisper-ctranslate2 e whisper.cpp.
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
