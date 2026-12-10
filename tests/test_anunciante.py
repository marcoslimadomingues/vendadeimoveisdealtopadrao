"""Contato do anunciante: o interessado fala com o proprietário ou o corretor escolhido por ele."""
from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from app import create_app  # noqa: E402

SLUG = "cobertura-duplex-mucuripe-480m2"
NUMERO = "5585999990000"


def montar(tmp_path, anunciante):
    dados = tmp_path / "data"
    shutil.copytree(ROOT / "data", dados)
    imoveis = json.loads((ROOT / "tests" / "dados" / "imoveis.json").read_text(encoding="utf-8"))
    next(i for i in imoveis if i["slug"] == SLUG)["anunciante"] = anunciante
    (dados / "imoveis.json").write_text(json.dumps(imoveis, ensure_ascii=False), encoding="utf-8")
    return create_app(dados, bot_log=tmp_path / "b.jsonl").test_client()


def test_ficha_e_barra_do_celular_vao_para_o_proprietario(tmp_path):
    client = montar(tmp_path, {"tipo": "proprietario", "whatsapp": NUMERO})
    html = client.get(f"/imoveis/{SLUG}/").get_data(as_text=True)
    ficha = html.split('<main id="conteudo"')[1].split("</main>")[0]
    barra = html.split('class="barra-contato"')[1].split("</nav>")[0]
    for trecho in (ficha, barra):
        assert f"https://wa.me/{NUMERO}?text=" in trecho and f"tel:+{NUMERO}" in trecho
        assert "wa.me/5585988631025" not in trecho
    assert "Fale direto com o proprietário" in ficha and "Conversar com quem anuncia" in ficha
    assert '"seller"' not in html and '"offeredBy"' not in html


def test_corretor_aparece_com_nome_e_creci_dele(tmp_path):
    client = montar(tmp_path, {"tipo": "corretor", "whatsapp": NUMERO, "nome": "Corretor Teste", "creci": "CRECI-CE 1-F"})
    html = client.get(f"/imoveis/{SLUG}/").get_data(as_text=True)
    assert "Corretor Teste (CRECI-CE 1-F)" in html


@pytest.mark.parametrize("ruim", [{"tipo": "corretor", "whatsapp": NUMERO},
                                  {"tipo": "proprietario", "whatsapp": "(85) 99999-0000"},
                                  {"tipo": "outro", "whatsapp": NUMERO}])
def test_anunciante_incompleto_falha_o_build(tmp_path, ruim):
    with pytest.raises(ValueError, match="anunciante|corretor"):
        montar(tmp_path, ruim)
