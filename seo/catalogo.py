"""Catálogo dos imóveis à venda em JSON, para agentes de IA. Só entra o que o imóvel informou."""
from __future__ import annotations

CAMPOS = (("preco", "preco"), ("preco_m2", "preco_m2"), ("area_privativa", "area_privativa_m2"),
          ("suites", "suites"), ("vagas", "vagas"), ("ano_construcao", "ano_construcao"),
          ("condominio_mensal", "condominio_mensal"), ("iptu_anual", "iptu_anual"),
          ("custo_mensal", "custo_fixo_mensal"), ("itbi_estimado", "itbi_estimado"),
          ("itbi_antecipado", "itbi_pago_antes_da_escritura"), ("a_venda_desde", "a_venda_desde"),
          ("disponivel_confirmado_em", "disponibilidade_confirmada_em"), ("data_atualizacao", "atualizado_em"))


def catalogo_imoveis(repo, base: str) -> dict:
    s = repo.site
    itens = []
    for i in repo.ativos():
        an = i.get("anunciante")
        item = {"codigo": i["codigo"], "url": base + i["path"], "titulo": i["titulo"], "tipo": i["tipo"],
                "bairro": repo.bairros[i["bairro"]]["nome"], "cidade": s["cidade"]["nome"],
                "uf": s["cidade"]["uf"], "situacao": "à venda",
                **{saida: i[campo] for campo, saida in CAMPOS if i.get(campo) is not None},
                "descricao": i["resumo"], "fotos": [base + f["src"] for f in i["galeria"]],
                "whatsapp": "+" + (an["whatsapp"] if an else s["whatsapp"])}
        itens.append(item)
    return {"plataforma": s["nome"], "site": base + "/", "moeda": "BRL", "imoveis": itens}
