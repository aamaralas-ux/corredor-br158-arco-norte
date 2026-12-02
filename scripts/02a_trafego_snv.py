"""Tráfego rodoviário — VMDa do PNCT 2023 (DNIT, geoserviço público vw_pnct / rede PNCT 2023).

Entradas (todas públicas, geoserviço https://servicos.dnit.gov.br/dnitgeo/geoserver/ows):
  data/raw/dnit_pnct2023_full.json              (links do PNCT 2023 com VMDa_Crescente / VMDa_Decrescente / VMDa_Total)
  data/raw/dnit_snv_202607A_simplificada.geojson (SNV 202607A — geometria, superfície e obras VIGENTES; 00b_snv_202607A.py)

Junção (a camada é a malha 202607A; o VMDa vem dos links do PNCT 2023):
  cada trecho 202607A recebe a média do VMDa dos links PNCT da mesma BR que se sobrepõem ao seu eixo
  (tolerância ≈ 330 m), ponderada pela extensão sobreposta; exige-se sobreposição ≥ 30 % do eixo do trecho.
Transferência para a rede de simulação: cada link federal da rede é associado ao trecho SNV da mesma BR
cujo eixo está a menos de 1,5 km do ponto médio do link (maior sobreposição).

Saídas:
  data/geo/trafego_snv_dnit.geojson          (camada de tráfego para o mapa)
  data/processed/trafego_snv_dnit.csv        (tabela, sem geometria)
  data/processed/rede_link_vmda_snv.csv      (link da rede de simulação → trecho SNV → VMDa)
Classificação do VMDa: DADO OFICIAL (DNIT/PNCT 2023). O VMDa do PNCT combina contagens e expansão/modelagem;
trechos sem pavimento e conectores, em geral, não têm VMDa ("Não Simulável").
"""
import csv, collections, json, os
from shapely.geometry import shape, mapping, Point, LineString
from shapely.strtree import STRtree

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, "data", "raw")
GEO = os.path.join(ROOT, "data", "geo")
PROC = os.path.join(ROOT, "data", "processed")
BBOX = (-57.0, -17.0, -43.0, -1.3)

SUP = {"PAV": "Pavimentada", "DUP": "Duplicada", "EOD": "Em obras de duplicação", "EOP": "Em obras de pavimentação",
       "IMP": "Implantada (leito natural melhorado)", "EOI": "Em obras de implantação", "LEN": "Leito natural",
       "PLA": "Planejada", "TRV": "Travessia", "N_PAV": "Não pavimentada"}
PAVIMENTADA = {"PAV", "DUP", "EOD"}


def i(v):
    try:
        return int(float(v))
    except (TypeError, ValueError):
        return None


def f(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


# Geometria e situação física: SNV 202607A (vigente). Tráfego: VMDa dos links do PNCT 2023 (público).
geo = json.load(open(os.path.join(RAW, "dnit_snv_202607A_simplificada.geojson"), encoding="utf-8"))["features"]
geo = [g for g in geo if g["geometry"]]
_pn = json.load(open(os.path.join(RAW, "dnit_pnct2023_full.json"), encoding="utf-8"))["features"]
pnct = [(shape(fe["geometry"]), fe["properties"]) for fe in _pn
        if fe["geometry"] and (fe["properties"].get("VMDa_Total") or 0) > 0 and str(fe["properties"].get("Codigo_BR", "")).isdigit()]
pnct_tree = STRtree([g for g, _ in pnct])
TOL = 0.003   # ≈ 330 m


def vmda_pnct(geom, p):
    """Média do VMDa dos links PNCT 2023 da mesma BR sobre o eixo do trecho, ponderada pela extensão sobreposta."""
    br = str(p["Codigo_BR"]).lstrip("0")
    tot, sc, sd, ids = 0.0, 0.0, 0.0, []
    for k in pnct_tree.query(geom.buffer(TOL)):
        g, pp = pnct[k]
        if str(pp["Codigo_BR"]).lstrip("0") != br:
            continue
        ov = geom.intersection(g.buffer(TOL)).length
        if ov <= 0:
            continue
        tot += ov
        sc += ov * (pp["VMDa_Crescente"] or 0)
        sd += ov * (pp["VMDa_Decrescente"] or 0)
        ids.append(str(pp["id_pnct"]))
    if not ids or tot / max(geom.length, 1e-9) < 0.3 or round(sc / tot) + round(sd / tot) <= 0:
        return None, None, None, 0.0
    return round(sc / tot), round(sd / tot), ";".join(ids), tot / max(geom.length, 1e-9)


feats, tab, stats = [], [], collections.Counter()
for g in geo:
    gp = g["properties"]
    geom = shape(g["geometry"])
    minx, miny, maxx, maxy = geom.bounds
    if maxx < BBOX[0] or minx > BBOX[2] or maxy < BBOX[1] or miny > BBOX[3]:
        continue
    c, d, ids, cob = vmda_pnct(geom, gp)
    metodo = f"sobreposição com links PNCT 2023 ({min(cob, 1):.0%} do eixo)" if ids else None
    stats["com VMDa PNCT" if ids else "sem VMDa na fonte"] += 1
    sup = gp["Superficie_Federal"]
    if sup == "PLA" and gp.get("Superficie_Estadual_Coincidente"):
        sup_fis = gp["Superficie_Estadual_Coincidente"]   # federal planejada sobre rodovia estadual existente
    else:
        sup_fis = sup
    props = dict(
        codigo_snv=gp["Codigo_SNV"], links_pnct=ids,
        br=f"BR-{int(gp['Codigo_BR']):03d}", uf=gp["Unidade_Federacao"],
        tipo_trecho=gp["Nome_Tipo_Trecho"], local_inicio=gp["Local_Inicio"], local_fim=gp["Local_Fim"],
        km_inicio=gp["Quilometragem_Inicio"], km_fim=gp["Quilometragem_Fim"], extensao_km=gp["Extensao"],
        superficie=sup, superficie_desc=SUP.get(sup, sup), superficie_fisica=sup_fis,
        obra=gp.get("Obra"), obra_desc=SUP.get(gp.get("Obra"), gp.get("Obra")),
        estadual_coincidente=gp.get("Estadual_Coincidente"),
        jurisdicao=gp["Administracao"], unidade_local=gp["Unidade_Local"],
        vmda_crescente=c, vmda_decrescente=d, vmda_total=(c + d) if c is not None and d is not None else None,
        versao_snv_geometria=gp["Versao_SNV"], fonte_trafego="PNCT 2023", metodo_juncao=metodo or "sem VMDa na fonte",
        fonte="Geometria e superfície: DNIT SNV 202607A; VMDa: DNIT — PNCT 2023 (geoserviço público)",
        classificacao="DADO OFICIAL" if c is not None else "SEM DADO NA FONTE")
    feats.append(dict(type="Feature", geometry=mapping(geom), properties=props))
    tab.append(props)
print("junção VMDa → trechos 202607A:", dict(stats))

json.dump({"type": "FeatureCollection", "features": feats}, open(os.path.join(GEO, "trafego_snv_dnit.geojson"), "w", encoding="utf-8"),
          ensure_ascii=False, separators=(",", ":"))
with open(os.path.join(PROC, "trafego_snv_dnit.csv"), "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=list(tab[0].keys()))
    w.writeheader()
    w.writerows(tab)

# ---------------------------------------------------------------- transferência para a rede de simulação
snv_lines = [(shape(fe["geometry"]), fe["properties"]) for fe in feats]
tree = STRtree([g for g, _ in snv_lines])
out = []
pn = json.load(open(os.path.join(RAW, "dnit_pnct2023_full.json"), encoding="utf-8"))["features"]
n_ok = 0
for fe in pn:
    p = fe["properties"]
    if not fe["geometry"] or not p["Codigo_BR"] or not p["Codigo_BR"].isdigit():
        continue
    ls = shape(fe["geometry"])
    mid = ls.interpolate(0.5, normalized=True)
    br = f"BR-{int(p['Codigo_BR']):03d}"
    best, bd = None, 1e9
    for k in tree.query(mid.buffer(0.015)):
        g, sp = snv_lines[k]
        if sp["br"] != br:
            continue
        dist = g.distance(mid)
        if dist < bd:
            best, bd = sp, dist
    if best is None:
        continue   # link estadual/sem correspondente federal → sem VMDa federal
    n_ok += 1
    out.append(dict(link=f"R{p['id_pnct']}", br=br, uf=p["Unidade_Federacao"], codigo_snv=best["codigo_snv"],
                    dist_m=round(bd * 111000), vmda_crescente=best["vmda_crescente"], vmda_decrescente=best["vmda_decrescente"],
                    vmda_total=best["vmda_total"], superficie=best["superficie"], superficie_fisica=best["superficie_fisica"],
                    obra=best["obra"],
                    local_inicio=best["local_inicio"], local_fim=best["local_fim"]))
with open(os.path.join(PROC, "rede_link_vmda_snv.csv"), "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=list(out[0].keys()))
    w.writeheader()
    w.writerows(out)
print(f"trechos SNV na área: {len(feats)} (com VMDa: {sum(1 for t in tab if t['vmda_total'] is not None)}); links da rede associados: {n_ok}")
