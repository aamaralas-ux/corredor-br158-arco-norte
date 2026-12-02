"""Empreendimentos rodoviários do PNL 2050 (Eixo de Transporte Rodoviário nº 3) sobre os trechos do mapa.

Fonte: Ministério dos Transportes, Plano Nacional de Logística 2050, Relatório Completo, 1ª edição, ago/2026,
       p. 418–419 (docs/referencias/Plano-Nacional-de-Logistica-2050-Relatorio-Completo-1a-Edicao-Agosto-2026.pdf).
O PNL descreve cada empreendimento por pontos extremos, não por código SNV. A correspondência abaixo
(trecho SNV 202607A ou link da rede de simulação ↔ empreendimento) é ESTIMATIVA deste estudo, pelos pontos
extremos citados no PNL.

Entradas: data/geo/trafego_snv_dnit.geojson (malha SNV 202607A), data/geo/rede_rodoviaria.geojson (estaduais)
Saída:    data/geo/pnl2050_empreendimentos.geojson (uma feição por empreendimento, MultiLineString)
"""
import json, os
from shapely.geometry import shape, mapping, MultiLineString, LineString
from shapely.ops import linemerge

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GEO = os.path.join(ROOT, "data", "geo")
FONTE = "PNL 2050 (Ministério dos Transportes, ago/2026), Eixo de Transporte Rodoviário nº 3, p. 418–419"


def snv(cods):
    return lambda p: p.get("codigo_snv") in cods


def faixa(prefixo, ini, fim):
    """códigos SNV de um mesmo prefixo (ex.: 158BMT) com número entre ini e fim"""
    return lambda p: (p.get("codigo_snv") or "").startswith(prefixo) and ini <= int(p["codigo_snv"][-4:]) <= fim


EMP = [
    dict(id=1184, nome="Pavimentação BR-158/MT (Contorno da Terra Indígena Maraiwatsede/MT)", tipo="Implantação - Brownfield",
         jurisdicao="Federal", camada="snv", sel=faixa("158CMT", 1005, 1020),
         correspondencia="158CMT1005 a 158CMT1020 (contorno da TI no SNV 202607A)"),
    dict(id=1185, nome="Requalificação BR-158/BR-155/MT/PA (Fim do Contorno da Terra Indígena Maraiwatsede/MT - Marabá/PA)",
         tipo="Expansão", jurisdicao="Federal", camada="snv",
         sel=lambda p: faixa("158BMT", 170, 207)(p) or faixa("158BPA", 110, 150)(p) or (p.get("br") == "BR-155" and p.get("uf") == "PA"),
         correspondencia="158BMT0170 a 0207 (divisa PA/MT → Posto Luizinho), 158BPA0110 a 0150 (Redenção → divisa) e BR-155/PA (Redenção → Marabá)"),
    dict(id=1064, nome="Requalificação BR-158/MT (Água Boa/MT - MT-322/Bom Jesus do Araguaia/MT)", tipo="Expansão",
         jurisdicao="Federal", camada="snv", sel=faixa("158BMT", 220, 260),
         correspondencia="158BMT0220 (entr. MT-322/433, Alô Brasil) a 158BMT0260 (Água Boa)"),
    dict(id=1194, nome="Requalificação PA-287/PA-447 (Redenção/PA - Div. PA/TO)", tipo="Expansão", jurisdicao="Estadual",
         camada="rede", sel=lambda p, b: (p["rodovia"] == "287" and p["uf"] == "PA" and b[0] > -50.1) or (p["rodovia"] == "PA-447/TO-336" and p["uf"] == "PA"),
         correspondencia="PA-287 a leste de Redenção e travessia do Araguaia no lado do Pará (rede de simulação)"),
    dict(id=1195, nome="Requalificação TO-336/TO-335 (Div. PA/TO - BR-153/TO)", tipo="Expansão", jurisdicao="Estadual",
         camada="rede", sel=lambda p, b: (p["rodovia"] == "PA-447/TO-336" and p["uf"] == "TO") or (p["rodovia"] in ("336", "335") and p["uf"] == "TO" and b[2] < -48.46),
         correspondencia="Travessia do Araguaia no lado do Tocantins, TO-336 (até Guaraí) e TO-335 (até Colinas do Tocantins), ambas até a BR-153 (rede de simulação)"),
]

trafego = json.load(open(os.path.join(GEO, "trafego_snv_dnit.geojson"), encoding="utf-8"))["features"]
rede = [f for f in json.load(open(os.path.join(GEO, "rede_rodoviaria.geojson"), encoding="utf-8"))["features"]
        if f["properties"].get("cenario_min", 0) == 0]
feats = []
for e in EMP:
    if e["camada"] == "snv":
        fs = [f for f in trafego if e["sel"](f["properties"])]
        trechos = sorted(f["properties"]["codigo_snv"] for f in fs)
    else:
        fs = [f for f in rede if e["sel"](f["properties"], shape(f["geometry"]).bounds)]
        trechos = sorted(f["properties"]["id"] for f in fs)
    linhas = []
    for f in fs:
        g = shape(f["geometry"])
        linhas += list(g.geoms) if g.geom_type == "MultiLineString" else [g]
    geom = linemerge(MultiLineString(linhas))
    ext = round(sum(f["properties"]["extensao_km"] or 0 for f in fs), 1)
    # ponto do rótulo: meio da linha mais longa do conjunto
    maior = max(geom.geoms, key=lambda l: l.length) if geom.geom_type == "MultiLineString" else geom
    pt = maior.interpolate(0.5, normalized=True)
    feats.append(dict(type="Feature", geometry=mapping(geom), properties=dict(
        id_pnl=e["id"], empreendimento=e["nome"], tipo_intervencao=e["tipo"], jurisdicao=e["jurisdicao"],
        extensao_km=ext, trechos=";".join(trechos), correspondencia=e["correspondencia"],
        rotulo=[round(pt.x, 4), round(pt.y, 4)], fonte=FONTE,
        classificacao="DADO OFICIAL (empreendimento); ESTIMATIVA (correspondência com os trechos)")))
    print(e["id"], len(fs), "trechos/links,", ext, "km")
json.dump({"type": "FeatureCollection", "features": feats}, open(os.path.join(GEO, "pnl2050_empreendimentos.geojson"), "w", encoding="utf-8"),
          ensure_ascii=False, separators=(",", ":"))
