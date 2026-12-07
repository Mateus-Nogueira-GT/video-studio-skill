"""Icons for motion templates: the full Lucide set (ISC, 2500+ line icons) ships in library/icons/lucide.json."""
from __future__ import annotations

import json
import re
import unicodedata
from functools import lru_cache
from pathlib import Path

from .util import LIBRARY, VSError

# Portuguese words people actually say -> Lucide names (the agent can also search in English).
PT = {
    "foguete": "rocket", "dinheiro": "banknote", "grana": "banknote", "moeda": "coins", "coracao": "heart",
    "estrela": "star", "raio": "zap", "energia": "zap", "check": "check", "certo": "check", "errado": "x",
    "erro": "circle-x", "alerta": "triangle-alert", "atencao": "triangle-alert", "ideia": "lightbulb",
    "lampada": "lightbulb", "relogio": "clock", "tempo": "clock", "calendario": "calendar", "agenda": "calendar",
    "casa": "house", "usuario": "user", "pessoa": "user", "pessoas": "users", "equipe": "users", "time": "users",
    "grafico": "chart-line", "crescimento": "trending-up", "queda": "trending-down", "alvo": "target",
    "meta": "target", "objetivo": "target", "trofeu": "trophy", "premio": "award", "carrinho": "shopping-cart",
    "compra": "shopping-bag", "sacola": "shopping-bag", "presente": "gift", "email": "mail", "mensagem": "message-circle",
    "chat": "message-circle", "telefone": "phone", "celular": "smartphone", "computador": "laptop",
    "notebook": "laptop", "camera": "camera", "video": "video", "musica": "music", "microfone": "mic",
    "fogo": "flame", "seguranca": "shield-check", "cadeado": "lock", "chave": "key", "mundo": "globe",
    "mapa": "map", "local": "map-pin", "localizacao": "map-pin", "pin": "map-pin", "livro": "book-open",
    "escola": "graduation-cap", "aula": "graduation-cap", "ferramenta": "wrench", "config": "settings",
    "configuracao": "settings", "busca": "search", "lupa": "search", "pesquisa": "search", "nuvem": "cloud",
    "sol": "sun", "lua": "moon", "folha": "leaf", "planta": "sprout", "saude": "heart-pulse", "cafe": "coffee",
    "comida": "utensils", "carro": "car", "aviao": "plane", "viagem": "plane", "seta": "arrow-right",
    "play": "play", "pause": "pause", "like": "thumbs-up", "curtir": "thumbs-up", "compartilhar": "share-2",
    "download": "download", "upload": "upload", "link": "link", "codigo": "code", "robo": "bot", "ia": "sparkles",
    "magica": "wand-sparkles", "brilho": "sparkles", "documento": "file-text", "arquivo": "file", "pasta": "folder",
    "cartao": "credit-card", "pix": "qr-code", "loja": "store", "empresa": "building-2", "predio": "building-2",
}


def _norm(s: str) -> str:
    s = unicodedata.normalize("NFKD", s.lower()).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9-]+", "-", s).strip("-")


@lru_cache(maxsize=1)
def _lucide() -> dict:
    return json.loads((LIBRARY / "icons" / "lucide.json").read_text(encoding="utf-8"))


@lru_cache(maxsize=1)
def _tags() -> dict:
    return json.loads((LIBRARY / "icons" / "lucide-tags.json").read_text(encoding="utf-8"))


def names() -> list[str]:
    return list(_lucide()["icons"])


def search(word: str, limit: int = 24) -> list[str]:
    w = _norm(word)
    if not w:
        return []
    icons = _lucide()["icons"]
    hits = []
    if PT.get(w) in icons:
        hits.append(PT[w])
    hits += [n for n in icons if n == w and n not in hits]
    hits += [n for n in icons if w in n.split("-") and n not in hits]
    hits += [n for n in icons if w in n and n not in hits]
    hits += [n for n, tags in _tags().items() if any(w == _norm(t) for t in tags) and n not in hits]
    return hits[:limit]


def svg(name_or_path: str, base: Path | None = None) -> str:
    """Full <svg> markup for a Lucide icon name (English or common Portuguese word) or a local .svg file."""
    v = str(name_or_path).strip()
    if v.lower().endswith(".svg"):
        p = Path(v)
        if not p.is_absolute() and base:
            p = base / p
        if not p.exists():
            raise VSError(f"SVG file not found: {p}", hint="Check the path, or use an icon name (vstudio icons search <word>).")
        return p.read_text(encoding="utf-8")
    icons = _lucide()["icons"]
    key = v if v in icons else _norm(v)
    if key not in icons:
        found = search(v, 1)
        if not found:
            raise VSError(f"Icon '{v}' not found.", hint="Search: python3 scripts/vstudio.py icons search <word>")
        key = found[0]
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
            f'stroke-width="2" stroke-linecap="round" stroke-linejoin="round" data-icon="{key}">{icons[key]}</svg>')
