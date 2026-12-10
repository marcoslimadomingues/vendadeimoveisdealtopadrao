"""Navegação até o imóvel: imóveis com foto logo abaixo do título, menu fixo e botões "Ver imóveis disponíveis"."""
from __future__ import annotations

import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from app import create_app  # noqa: E402

CSS = (ROOT / "static" / "css" / "style.css").read_text(encoding="utf-8")


@pytest.fixture(scope="module")
def home(tmp_path_factory):
    app = create_app(bot_log=tmp_path_factory.mktemp("l") / "b.jsonl")
    c = app.test_client()
    return c.get("/").get_data(as_text=True), app.config["REPO"]


def secoes(html: str) -> list[str]:
    """Ids das seções (aria-labelledby) e das seções de FAQ, na ordem do documento."""
    corpo = html.split('<main id="conteudo"')[1].split("</main>")[0]
    return re.findall(r'<section[^>]*aria-labelledby="([^"]+)"', corpo)


def corpo_de(html: str) -> str:
    return html.split('<main id="conteudo"')[1].split("</main>")[0]


def test_uma_frase_e_logo_os_imoveis_com_foto(home):
    """Decisão do dono (2026-12-10): uma frase diz o que é o portal; em seguida vêm os imóveis com foto."""
    html, repo = home
    corpo = corpo_de(html)
    assert secoes(html)[0] == "titulo-pagina"
    antes = corpo[:corpo.index('class="card card--imovel"')]
    assert antes.count("<p") == 1 and "acima de" in antes, "só a frase de apresentação antes da vitrine"
    capa = repo.ativos()[0]["galeria"][0]["src"]
    assert re.search(rf'<img src="{re.escape(capa)}"[^>]*fetchpriority="high"', corpo), "a 1ª foto carrega primeiro"


def test_home_enxuta_com_contato_em_destaque(home):
    html, repo = home
    corpo = corpo_de(html)
    assert secoes(html) == ["titulo-pagina", "como-funciona", "indicadores", "guias", "perguntas-frequentes"]
    assert "<table" not in corpo, "a tabela do m² fica no guia"
    palavras = len(re.sub(r"<[^>]+>", " ", re.sub(r"</?span[^>]*>", "", corpo)).split())
    assert palavras <= 600, palavras
    botoes = re.findall(r'<a class="botao" href="([^"]+)"', corpo)
    assert len(botoes) == 2 and all("wa.me/" in b for b in botoes), "o botão em destaque é sempre o WhatsApp"
    assert corpo.count('href="/imoveis/"') >= 2
    for destino in ("/guias/", "/guias/preco-m2-por-bairro-fortaleza/", *(b["path"] for b in repo.bairros.values()),
                    *(p["path"] for p in repo.pilares.values())):
        assert f'href="{destino}"' in corpo, destino
    for i in repo.ativos():
        assert f'href="{i["path"]}"' in html


def test_menu_imoveis_e_o_primeiro_item(home):
    html, _ = home
    menu = html.split('class="menu"')[1].split("</ul>")[0]
    assert re.search(r'<li><a href="/imoveis/"[^>]*>Imóveis</a></li>', menu.split("</li>")[0] + "</li>")


def test_cabecalho_fixo_na_rolagem():
    assert re.search(r"\.topo \{[^}]*position: sticky; top: 0;", CSS)
    # no celular a linha da marca sai e o menu fica; âncoras não ficam sob o cabeçalho
    blocos = CSS.split("@media (max-width: 40rem)")[1:]
    assert any(re.search(r"\.topo \{ top: -[\d.]+rem; \}", b) for b in blocos)
    assert "scroll-padding-top" in CSS


def test_nenhuma_pagina_nova():
    tracked = (ROOT / "templates").glob("*.html")
    nomes = {p.name for p in tracked}
    assert nomes == {"404.html", "_macros.html", "artigo.html", "bairro.html", "base.html", "contato.html",
                     "guias.html", "home.html", "imovel.html", "imoveis.html", "pilar.html", "radar.html",
                     "radar_edicao.html", "redirect.html", "sobre.html"}
