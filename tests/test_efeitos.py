"""Efeitos visuais só com CSS: texto e alt continuam no HTML, sem JavaScript, com reduced-motion respeitado."""
from __future__ import annotations

import html as html_lib
import json
import re
import shutil
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from app import create_app  # noqa: E402
from seo.efeitos import mascarar_titulos  # noqa: E402

CSS = (ROOT / "static" / "css" / "style.css").read_text(encoding="utf-8")
EPIC = "apartamento-396m2-epic-condominium-meireles"


@pytest.fixture(scope="module")
def epic(tmp_path_factory):
    """Ficha do imóvel real (data/imoveis.json), publicada em subpasta para conferir o prefixo."""
    dados = tmp_path_factory.mktemp("dados") / "data"
    shutil.copytree(ROOT / "data", dados)
    with pytest.MonkeyPatch.context() as mp:
        mp.setenv("SITE_URL", "https://exemplo.com.br/sub")
        client = create_app(dados, bot_log=dados.parent / "b.jsonl").test_client()
    imovel = next(i for i in json.loads((dados / "imoveis.json").read_text(encoding="utf-8")) if i["slug"] == EPIC)
    return client.get(f"/imoveis/{EPIC}/").get_data(as_text=True), imovel


def texto(html: str) -> str:
    return " ".join(html_lib.unescape(re.sub(r"<[^>]+>", "", html)).split())


def test_titulo_mascarado_mantem_o_texto():
    saida = mascarar_titulos('<h1 id="t">Imóveis  de luxo &amp; praia</h1>')
    assert saida.startswith('<h1 id="t"><span class="m"><span>Imóveis</span></span> ')
    assert texto(saida) == "Imóveis de luxo & praia"
    assert mascarar_titulos("<h1>com <em>marcação</em></h1>") == "<h1>com <em>marcação</em></h1>"


def test_historia_traz_todos_os_paragrafos_e_alts_no_html(epic):
    html, i = epic
    historia = html.split('<div class="historia historia--4">')[1].split("</section>")[0]
    for paragrafo, capitulo in zip(i["paragrafos"], i["capitulos"]):
        assert paragrafo in texto(historia) and capitulo["titulo"] in historia
        assert f'alt="{i["galeria"][capitulo["foto"]]["alt"]}"' in historia
    assert i["titulo"] in texto(re.search(r"<h1[^>]*>(.*?)</h1>", html, re.S)[1])
    assert re.findall(r"<script\b[^>]*>", html) == ['<script type="application/ld+json">']


def test_fotos_webp_existem_e_recebem_o_prefixo_da_subpasta(epic):
    html, _ = epic
    srcsets = re.findall(r'srcset="([^"]+)"', html)
    assert srcsets
    for item in (u for s in srcsets for u in s.split(", ")):
        url = item.split(" ")[0]
        assert url.startswith("/sub/static/"), url
        assert (ROOT / url.removeprefix("/sub/")).is_file(), url


def test_movimento_so_quando_o_aparelho_permite():
    assert "@media screen and (prefers-reduced-motion: no-preference)" in CSS
    antes = CSS.split("@media screen and (prefers-reduced-motion: no-preference)")[0]
    for regra in ("scroll-behavior", "@view-transition", "animation:", "position: sticky; top: 4.75rem"):
        assert regra not in antes, regra
