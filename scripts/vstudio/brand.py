"""Brand profile: the business context every video uses (name, logo, colors, fonts, @, call to action, tone).

Saved in the user's project as `marca/MARCA.md` (readable text for people + a JSON block for the engine), with the
logo and font files copied next to it, and a line `@marca/MARCA.md` in the project's CLAUDE.md so Claude Code reads
it in every conversation. The last saved brand is also remembered in ~/.video-studio-skill/brands.json, so the skill
finds it even when Claude Code is opened in another folder.

A project uses it with `"brand": "marca/MARCA.md"`: colors, fonts and logo/@/site/CTA fill every template.
"""
from __future__ import annotations

import json
import re
import shutil
import subprocess
from pathlib import Path

from . import ffmpeg as ff
from .util import CACHE, VSError, library_items, step

FOLDER = "marca"
FILE = "MARCA.md"
REGISTRY = CACHE / "brands.json"
JSON_RE = re.compile(r"```json\s*\n(.*?)\n```", re.S)
FIELDS = ("name", "about", "audience", "tone", "style", "colors", "fonts", "logo", "handle", "website", "cta",
          "tagline", "references", "avoid", "language")

CLAUDE_MD_BLOCK = """
## Marca (skill de vídeo)
Dados do negócio para todos os vídeos deste projeto — leia antes de editar qualquer vídeo:
@marca/MARCA.md
"""


# ----------------------------------------------------------------------------- find / load

def find(start: str | Path | None = None) -> Path | None:
    """marca/MARCA.md in the folder (or a parent), else the last brand saved on this computer."""
    d = Path(start or Path.cwd()).expanduser().resolve()
    for cand in [d, *d.parents]:
        f = cand / FOLDER / FILE
        if f.exists():
            return f
        if cand == Path.home():
            break
    try:
        last = json.loads(REGISTRY.read_text(encoding="utf-8")).get("last")
    except (OSError, ValueError):
        last = None
    return Path(last) if last and Path(last).exists() else None


def load(path: str | Path) -> dict:
    """Brand data with asset paths made absolute."""
    p = Path(path).expanduser()
    if p.is_dir():
        p = p / FOLDER / FILE if (p / FOLDER / FILE).exists() else p / FILE
    if not p.exists():
        raise VSError(f"Brand profile not found: {p}", hint="Create it with the onboarding (workflows/onboarding.md).")
    m = JSON_RE.search(p.read_text(encoding="utf-8"))
    if not m:
        raise VSError(f"{p} has no ```json block with the brand data.", hint="Recreate it with `vstudio brand init`.")
    try:
        data = json.loads(m.group(1))
    except ValueError as e:
        raise VSError(f"The brand data in {p} is not valid JSON ({e}).",
                      hint="A comma or quote was probably removed by hand. Fix it or run `vstudio brand init` again.")
    base = p.parent
    for k in ("logo",):
        if data.get(k):
            data[k] = str((base / data[k]).resolve()) if not Path(data[k]).is_absolute() else data[k]
    fonts = data.get("fonts") or {}
    for role, v in list(fonts.items()):
        if v and str(v).lower().endswith((".ttf", ".otf", ".woff", ".woff2")) and not Path(v).is_absolute():
            fonts[role] = str((base / v).resolve())
    data["_path"] = str(p.resolve())
    return data


def style_spec(brand: dict, style: str | dict | None = None) -> dict:
    """The `style` object a project gets from the brand: base style + colors + fonts + brand content for templates."""
    spec = {"id": brand.get("style") or "comercial"}
    if isinstance(style, str):
        spec["id"] = style
    colors = brand.get("colors") or {}
    for k in ("accent", "ink", "paper"):
        if colors.get(k):
            spec[k] = colors[k]
    fonts = {k: v for k, v in (brand.get("fonts") or {}).items() if v}
    if fonts:
        spec["fonts"] = fonts
    # generic names fill every template that has them; "template.param" keys only that template
    tp = {"brand": brand.get("name"), "handle": brand.get("handle"), "url": brand.get("website"),
          "tagline": brand.get("tagline"), "cta": brand.get("cta"),
          "cta-end.text": brand.get("cta"),
          # demo copy in templates must never show up in a brand's video: blank it unless the brand has its own
          "cta-end.subline": brand.get("website") or "",
          "logo-reveal.tagline": brand.get("tagline") or "",
          "logo-draw.tagline": brand.get("tagline") or "",
          "cta-end.handle": brand.get("handle") or "",
          "end-screen.title": brand.get("tagline") or brand.get("name") or "",
          "end-screen.cta": brand.get("cta") or "", "end-screen.handle": brand.get("handle") or "",
          "end-screen.url": brand.get("website") or "",
          "social-handle.handle": brand.get("handle") or ""}
    if brand.get("logo"):
        tp["logo"] = brand["logo"]
        tp["logo-bug.image"] = brand["logo"]
    spec["template_params"] = {k: v for k, v in tp.items() if v or "." in k}   # "" blanks a template's demo text
    spec["_brand_path"] = brand.get("_path")
    if isinstance(style, dict):          # explicit choices in the project win over the brand
        spec.update({k: v for k, v in style.items() if k != "template_params"})
        spec["template_params"] = {**spec["template_params"], **(style.get("template_params") or {})}
    return spec


def apply_to_project(project: dict, base: Path) -> dict:
    """`"brand": "marca/MARCA.md"` -> the project's style carries the brand."""
    ref = project.get("brand")
    if not ref:
        return project
    if ref == "auto":
        p = find(base)
        if not p:
            raise VSError("The project says \"brand\": \"auto\" but no brand is saved yet.",
                          hint="Run the onboarding first (workflows/onboarding.md).")
    else:
        p = Path(ref).expanduser()
        if not p.is_absolute():
            p = base / p
    brand = load(p)
    out = dict(project)
    out["style"] = style_spec(brand, project.get("style"))
    return out


# ----------------------------------------------------------------------------- create / update

def _copy_asset(src: str | None, dest_dir: Path, stem: str) -> str | None:
    if not src:
        return None
    s = Path(src).expanduser()
    if not s.exists():
        raise VSError(f"File not found: {s}", hint="Drag the file into the chat again, or check the path.")
    if s.resolve().parent == dest_dir.resolve():
        return s.name
    target = dest_dir / f"{stem}{s.suffix.lower()}"
    shutil.copy2(s, target)
    return target.name


def _md(data: dict) -> str:
    c, f = data.get("colors") or {}, data.get("fonts") or {}
    styles = library_items("styles")
    st = styles.get(data.get("style") or "", {})

    def line(label, v):
        return f"- **{label}:** {v}" if v else f"- **{label}:** (não informado)"
    machine = {k: data.get(k) for k in FIELDS if data.get(k) not in (None, "", [], {})}
    refs = data.get("references") or []
    lines = [
        f"# Marca: {data.get('name') or 'sem nome'}", "",
        "Este arquivo guarda o jeito do seu negócio para a IA usar em todos os vídeos. Você pode editar os textos",
        "abaixo à vontade, ou pedir na conversa (ex.: \"muda a cor da marca para verde-escuro\").", "",
        "## O negócio",
        line("O que faz", data.get("about")),
        line("Para quem", data.get("audience")),
        line("Jeito de falar", data.get("tone")),
        line("Evitar", data.get("avoid")), "",
        "## Identidade visual",
        line("Estilo de edição", f"{st.get('name', data.get('style'))} — {st.get('feels_like', '')}" if data.get("style") else None),
        line("Cor principal (destaque)", c.get("accent")),
        line("Cor do texto", c.get("ink")),
        line("Cor de fundo", c.get("paper")),
        line("Fonte dos títulos", Path(f["display"]).name if f.get("display") else None),
        line("Fonte dos textos", Path(f["body"]).name if f.get("body") else None),
        line("Logo", data.get("logo")), "",
        "## Redes e chamada",
        line("Instagram / @", data.get("handle")),
        line("Site", data.get("website")),
        line("Chamada para ação", data.get("cta")),
        line("Slogan", data.get("tagline")), "",
        "## Referências que a pessoa gosta",
        *([f"- {r}" for r in refs] or ["- (nenhuma)"]), "",
        "## Instruções para a IA",
        "- Antes de editar qualquer vídeo deste projeto, use esta marca: no projeto de vídeo coloque",
        "  `\"brand\": \"auto\"` (cores, fontes, logo, @, site e chamada entram sozinhos nas animações).",
        "- Escreva títulos e legendas no jeito de falar descrito acima, para o público descrito acima.",
        "- Só pergunte ao usuário o que é específico de cada vídeo (onde vai postar, o assunto, o que destacar).",
        "- Se o usuário pedir para mudar algo da marca, atualize com `vstudio brand init` (mantém o resto).", "",
        "<!-- Dados que a skill de vídeo lê. Se editar à mão, mantenha as aspas e vírgulas. -->",
        "```json", json.dumps(machine, indent=2, ensure_ascii=False), "```", ""]
    return "\n".join(lines)


def init(project_dir: str | Path, data: dict, logo: str | None = None, font_display: str | None = None,
         font_body: str | None = None, claude_md: bool = True) -> Path:
    """Create or update marca/MARCA.md in project_dir (keeps fields not given), copy assets, link from CLAUDE.md."""
    pdir = Path(project_dir).expanduser().resolve()
    from .util import ROOT
    if pdir == ROOT.resolve() or ROOT.resolve() in pdir.parents:
        raise VSError("The brand must be saved in the user's folder, not inside the skill.",
                      hint="Pass --dir <the folder Claude Code is open in> (the user's project folder).")
    mdir = pdir / FOLDER
    mdir.mkdir(parents=True, exist_ok=True)
    path = mdir / FILE
    old = {}
    if path.exists():
        try:
            old = load(path)
        except VSError:
            old = {}
        old.pop("_path", None)
        for k in ("logo",):            # keep stored paths relative
            if old.get(k) and Path(old[k]).parent == mdir:
                old[k] = Path(old[k]).name
        for role, v in list((old.get("fonts") or {}).items()):
            if v and Path(v).parent == mdir:
                old["fonts"][role] = Path(v).name
    unknown = set(data) - set(FIELDS)
    if unknown:
        raise VSError(f"Unknown brand field(s): {', '.join(sorted(unknown))}", hint="Fields: " + ", ".join(FIELDS))
    merged = {**old, **{k: v for k, v in data.items() if v not in (None, "")}}
    for k in ("colors", "fonts"):
        merged[k] = {**(old.get(k) or {}), **(data.get(k) or {})}
        merged[k] = {kk: vv for kk, vv in merged[k].items() if vv}
    if merged.get("style") and merged["style"] not in library_items("styles"):
        raise VSError(f"Unknown style '{merged['style']}'.", hint="Options: " + ", ".join(library_items("styles")))
    for role in ("accent", "ink", "paper"):
        v = merged.get("colors", {}).get(role)
        if v and not re.fullmatch(r"#[0-9A-Fa-f]{6}", v):
            raise VSError(f"Color '{v}' must look like #1A2B3C.", hint="Convert color names to hex before saving.")
    if logo:
        merged["logo"] = _copy_asset(logo, mdir, "logo")
    if font_display:
        merged.setdefault("fonts", {})["display"] = _copy_asset(font_display, mdir, "fonte-titulos")
    if font_body:
        merged.setdefault("fonts", {})["body"] = _copy_asset(font_body, mdir, "fonte-textos")
    for role, v in list((merged.get("fonts") or {}).items()):   # a family name must be one we can download
        if v and not v.lower().endswith((".ttf", ".otf", ".woff", ".woff2")):
            from .fonts import FAMILIES
            if v not in FAMILIES:
                raise VSError(f"Font '{v}' is not available to download.",
                              hint="Use one of: " + ", ".join(FAMILIES) + " — or pass the font file (.ttf/.otf).")
    path.write_text(_md(merged), encoding="utf-8")
    if claude_md:
        cm = pdir / "CLAUDE.md"
        text = cm.read_text(encoding="utf-8") if cm.exists() else ""
        if "@marca/MARCA.md" not in text:
            cm.write_text((text.rstrip() + "\n" if text.strip() else "") + CLAUDE_MD_BLOCK, encoding="utf-8")
        am = pdir / "AGENTS.md"   # other agents (Codex, Cursor…) read AGENTS.md
        if am.exists() and "marca/MARCA.md" not in am.read_text(encoding="utf-8"):
            am.write_text(am.read_text(encoding="utf-8").rstrip() + "\n\nMarca para vídeos: leia marca/MARCA.md.\n",
                          encoding="utf-8")
    try:
        REGISTRY.parent.mkdir(parents=True, exist_ok=True)
        REGISTRY.write_text(json.dumps({"last": str(path)}, indent=1), encoding="utf-8")
    except OSError:
        pass
    load(path)   # proves it parses
    return path


# ----------------------------------------------------------------------------- helpers for the onboarding

def colors_from_image(image: str | Path, n: int = 6) -> list[str]:
    """Main colors of a logo/image (most saturated first), ignoring near-white, near-black and transparency."""
    img = Path(image).expanduser()
    if not img.exists():
        raise VSError(f"File not found: {img}")
    raw = subprocess.run([ff.ffmpeg_bin(), "-v", "error", "-i", str(img), "-vf",
                          "scale=96:96:force_original_aspect_ratio=decrease,format=rgba", "-frames:v", "1",
                          "-f", "rawvideo", "-"], capture_output=True).stdout
    buckets: dict[tuple, int] = {}
    for i in range(0, len(raw) - 3, 4):
        r, g, b, a = raw[i:i + 4]
        if a < 128:
            continue
        mx, mn = max(r, g, b), min(r, g, b)
        if mx > 238 and mn > 230 or mx < 22:
            continue
        key = (r // 24, g // 24, b // 24)
        buckets[key] = buckets.get(key, 0) + 1
    if not buckets:
        return []
    top = sorted(buckets.items(), key=lambda kv: -kv[1])[: n * 3]
    cols = []
    for (r, g, b), cnt in top:
        rgb = (r * 24 + 12, g * 24 + 12, b * 24 + 12)
        sat = (max(rgb) - min(rgb)) / max(1, max(rgb))
        cols.append((sat > 0.25, cnt, "#%02X%02X%02X" % rgb))
    cols.sort(key=lambda c: (not c[0], -c[1]))
    out = []
    for _, _, h in cols:
        if all(sum(abs(int(h[i:i + 2], 16) - int(o[i:i + 2], 16)) for i in (1, 3, 5)) > 60 for o in out):
            out.append(h)
    return out[:n]


def _rgb(h: str) -> dict:
    h = h.lstrip("#")
    try:
        return {"r": int(h[0:2], 16), "g": int(h[2:4], 16), "b": int(h[4:6], 16), "a": 1}
    except ValueError:
        return {"r": 88, "g": 96, "b": 104, "a": 1}


def preview(brand_path: str | Path, out: str | Path, styles: list[str] | None = None) -> Path:
    """One picture showing the brand applied: a title, the name tag and the closing call, per style."""
    from .browser import screenshot_html
    from .render import _resolve_assets, _to_url, scoped_params
    from .styles import resolve
    from .fonts import ensure
    from .util import LIBRARY, load_json, workdir
    brand = load(brand_path)
    styles = styles or [brand.get("style") or "comercial"]
    tmp = workdir("brand-")
    W, H = 540, 960
    tiles = []
    name = brand.get("name") or "Sua marca"
    allst = library_items("styles")
    for sid in styles:
        st = resolve(style_spec(brand, sid))
        numbered = len(styles) > 1
        kicker = f"{allst[sid].get('order', '')} · {allst[sid].get('name', sid)}" if numbered else \
            (name if brand.get("tagline") else "")
        ensure([f for f in st["fonts"].values() if f])
        first = ("logo-reveal", {"show_brand": True}) if brand.get("logo") else \
                ("title-card", {"title": name, "subtitle": brand.get("tagline") or ""})
        for tid, params in (first,
                            ("word-stack", {"text": brand.get("tagline") or name, "kicker": kicker}),
                            ("cta-end", {})):
            meta = load_json(LIBRARY / "motion" / tid / "template.json")
            full = {k: v.get("default") for k, v in meta["params"].items()}
            full.update(scoped_params(st.get("template_params", {}), tid, meta["params"]))
            full.update({k: v for k, v in params.items() if k in full})
            _resolve_assets(meta, full, Path.cwd())
            full = _to_url(full, Path.cwd())
            png = tmp / f"{sid}-{tid}.png"
            overlay = meta.get("kind") == "overlay"
            screenshot_html(LIBRARY / "motion" / tid / "index.html", png, width=W, height=H,
                            t=min(2.4, meta.get("default_duration", 4) - 0.6), params=full,
                            duration=meta.get("default_duration", 4), style=st,
                            background=_rgb(st["tokens"].get("paper", "#585F68")) if overlay else None)
            tiles.append(png)
    out = Path(out)
    cols = 3
    rows = len(styles)
    inputs = sum((["-i", str(t)] for t in tiles), [])
    tw, th = (360, 640) if rows <= 2 else (240, 427)
    graph = "".join(f"[{i}]scale={tw}:{th}[s{i}];" for i in range(len(tiles)))
    graph += "".join(f"[s{i}]" for i in range(len(tiles))) + f"xstack=inputs={len(tiles)}:layout=" + "|".join(
        f"{(i % cols) * tw}_{(i // cols) * th}" for i in range(len(tiles))) + ":fill=black"
    ff.run([*inputs, "-filter_complex", graph, "-frames:v", "1", str(out)])
    step(f"brand preview ({rows} style(s)) -> {out}")
    shutil.rmtree(tmp, ignore_errors=True)
    return out
