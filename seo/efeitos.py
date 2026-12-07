"""Apoio aos efeitos visuais feitos só com CSS (o site não usa JavaScript).

- `mascarar_titulos`: envolve cada palavra do <h1> em <span>, para o CSS revelar o título saindo de
  uma máscara. O texto continua inteiro no HTML, na mesma ordem e com os mesmos espaços.
- `webp_srcset`: versões WebP de uma foto (geradas por tools/fotos_imovel.py), quando existirem.
"""
from __future__ import annotations

import re
from pathlib import Path

STATIC_DIR = Path(__file__).resolve().parent.parent / "static"
LARGURA_PEQUENA = 640
H1 = re.compile(r"<h1\b(?P<attrs>[^>]*)>(?P<texto>[^<]+)</h1>")


def mascarar_titulos(html: str) -> str:
    def h1(m: re.Match) -> str:
        palavras = " ".join(f'<span class="m"><span>{p}</span></span>' for p in m["texto"].split())
        return f"<h1{m['attrs']}>{palavras}</h1>"

    return H1.sub(h1, html)


def webp_srcset(src: str, largura: int) -> str:
    """srcset WebP de /static/…/foto.jpg: foto-640.webp e foto.webp. Vazio se os arquivos não existem."""
    if not src.startswith("/static/") or not src.endswith(".jpg"):
        return ""
    base = src.removesuffix(".jpg")
    versoes = [(f"{base}-{LARGURA_PEQUENA}.webp", LARGURA_PEQUENA), (f"{base}.webp", largura)]
    if not all((STATIC_DIR / url.removeprefix("/static/")).is_file() for url, _ in versoes):
        return ""
    return ", ".join(f"{url} {w}w" for url, w in versoes)
