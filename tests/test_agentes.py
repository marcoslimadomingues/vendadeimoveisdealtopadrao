"""llms-full.txt, catálogo em JSON e os dados de preço na ficha: tudo sai do data/imoveis.json."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from app import create_app  # noqa: E402
from seo.formatting import brl  # noqa: E402


@pytest.fixture(scope="module")
def ctx(tmp_path_factory):
    app = create_app(bot_log=tmp_path_factory.mktemp("l") / "b.jsonl")
    return app.test_client(), app.config["REPO"]


def test_catalogo_e_llms_full_batem_com_a_ficha(ctx):
    client, repo = ctx
    r = client.get("/catalogo-imoveis.json")
    assert r.status_code == 200 and r.mimetype == "application/json"
    catalogo = {i["codigo"]: i for i in r.get_json()["imoveis"]}
    completo = client.get("/llms-full.txt").get_data(as_text=True)
    assert "None" not in completo and "&#" not in completo
    for i in repo.ativos():
        item = catalogo[i["codigo"]]
        assert item.get("preco") == i["preco"] and None not in item.values()
        ficha = client.get(i["path"]).get_data(as_text=True)
        assert i["titulo"] in completo
        if i["preco"]:
            for valor in (brl(i["preco"]), brl(i["itbi_estimado"]), brl(i["itbi_antecipado"])):
                assert valor in ficha and valor in completo, valor
    assert "/llms-full.txt" in client.get("/llms.txt").get_data(as_text=True)


def test_total_anual_usa_o_iptu_informado(ctx):
    client, repo = ctx
    for i in repo.ativos():
        if i["iptu_anual"]:
            ficha = client.get(i["path"]).get_data(as_text=True)
            tabela = ficha.split('id="custos"')[1].split("</table>")[0]
            assert f">{brl(i['iptu_anual'])}</td>" in tabela and f">{brl(i['custo_anual'])}</td>" in tabela
