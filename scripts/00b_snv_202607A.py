"""SNV 202607A (DNIT, shapefile entregue em data/202607A/) — geometria e situação física vigentes da malha federal.

Substitui a geometria/superfície do SNV 202301B (scripts/00_fetch_snv.py) como retrato ATUAL da rede federal.
O VMDa vem do PNCT 2023 do DNIT (ver 02a_trafego_snv.py).

Entrada:  data/202607A/SNV_202607A.shp (+ .dbf/.shx/.prj; SIRGAS 2000 geográfico, UTF-8)
          data/raw/dnit_snv_geom_simplificada.geojson (SNV 202301B, para a comparação)
Saídas:   data/raw/dnit_snv_202607A_simplificada.geojson  (MT, PA, TO, MA, GO; geometria simplificada 0,0005°)
          data/processed/snv_202301B_vs_202607A.csv       (comparação trecho a trecho, por código SNV)
Requer:   pyshp (pip install pyshp) e shapely.
"""
import collections, csv, json, os
import shapefile
from shapely.geometry import shape, mapping

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, "data", "raw")
PROC = os.path.join(ROOT, "data", "processed")
UFS = ("MT", "PA", "TO", "MA", "GO")
BBOX = (-57.0, -17.0, -43.0, -1.3)   # mesma área de estudo de 02a_trafego_snv.py

# nomes do shapefile (truncados a 10 caracteres) → nomes usados no projeto (iguais aos do WFS vw_snv_rod)
CAMPOS = {"id_trecho_": "id_snv", "vl_br": "Codigo_BR", "sg_uf": "Unidade_Federacao", "sg_tipo_tr": "Sigla_Tipo_Trecho",
          "nm_tipo_tr": "Nome_Tipo_Trecho", "vl_codigo": "Codigo_SNV", "ds_coinc": "Coincidencia_Federal",
          "ds_local_i": "Local_Inicio", "ds_local_f": "Local_Fim", "vl_km_inic": "Quilometragem_Inicio",
          "vl_km_fina": "Quilometragem_Fim", "vl_extensa": "Extensao", "ds_sup_fed": "Superficie_Federal",
          "ds_obra": "Obra", "ul": "Unidade_Local", "ds_jurisdi": "Administracao", "ds_tipo_ad": "Tipo_Administracao",
          "ds_ato_leg": "Ato_Legal", "est_coinc": "Estadual_Coincidente", "sup_est_co": "Superficie_Estadual_Coincidente",
          "sg_legenda": "Legenda", "versao_snv": "Versao_SNV"}

r = shapefile.Reader(os.path.join(ROOT, "data", "202607A", "SNV_202607A.shp"), encoding="utf-8")
feats = []
for sr in r.iterShapeRecords():
    d = sr.record.as_dict()
    if d["sg_uf"] not in UFS or not sr.shape.points:
        continue
    p = {novo: (d[orig] if d[orig] != "" else None) for orig, novo in CAMPOS.items()}
    feats.append({"type": "Feature", "properties": p,
                  "geometry": mapping(shape(sr.shape.__geo_interface__).simplify(0.0005))})
json.dump({"type": "FeatureCollection", "features": feats},
          open(os.path.join(RAW, "dnit_snv_202607A_simplificada.geojson"), "w", encoding="utf-8"), ensure_ascii=False)


# ------------------------------------------------------------------ comparação 202301B × 202607A
def na_area(g):
    x0, y0, x1, y1 = shape(g).bounds
    return not (x1 < BBOX[0] or x0 > BBOX[2] or y1 < BBOX[1] or y0 > BBOX[3])


old = {f["properties"]["Codigo_SNV"]: f for f in json.load(open(os.path.join(RAW, "dnit_snv_geom_simplificada.geojson"), encoding="utf-8"))["features"]}
new = {f["properties"]["Codigo_SNV"]: f for f in feats}
linhas, cont = [], collections.Counter()
for cod in sorted(set(old) | set(new)):
    o, n = old.get(cod), new.get(cod)
    po, pn = (o or {}).get("properties", {}), (n or {}).get("properties", {})
    g = (n or o)["geometry"]
    area = bool(g) and na_area(g)
    if o and not n:
        tipo = "removido em 202607A"
    elif n and not o:
        tipo = "novo em 202607A"
    else:
        mud = []
        if po["Superficie_Federal"] != pn["Superficie_Federal"]:
            mud.append("superfície")
        if (po.get("Obra") or None) != (pn.get("Obra") or None):
            mud.append("obra")
        if abs((po["Extensao"] or 0) - (pn["Extensao"] or 0)) >= 0.5:
            mud.append("extensão")
        if abs((po["Quilometragem_Inicio"] or 0) - (pn["Quilometragem_Inicio"] or 0)) >= 0.5:
            mud.append("km")
        tipo = "alterado: " + ", ".join(mud) if mud else "igual"
    cont[(tipo.split(":")[0], area)] += 1
    q = pn or po
    linhas.append(dict(codigo_snv=cod, br=q["Codigo_BR"], uf=q["Unidade_Federacao"], tipo_trecho=q["Sigla_Tipo_Trecho"],
                       na_area_estudo=area, situacao=tipo,
                       superficie_202301B=po.get("Superficie_Federal"), superficie_202607A=pn.get("Superficie_Federal"),
                       obra_202301B=po.get("Obra"), obra_202607A=pn.get("Obra"),
                       km_ini_202301B=po.get("Quilometragem_Inicio"), km_fim_202301B=po.get("Quilometragem_Fim"),
                       km_ini_202607A=pn.get("Quilometragem_Inicio"), km_fim_202607A=pn.get("Quilometragem_Fim"),
                       extensao_202301B=po.get("Extensao"), extensao_202607A=pn.get("Extensao"),
                       local_inicio=q["Local_Inicio"], local_fim=q["Local_Fim"]))
with open(os.path.join(PROC, "snv_202301B_vs_202607A.csv"), "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=list(linhas[0].keys()))
    w.writeheader()
    w.writerows(linhas)
print("trechos 202607A (5 UFs):", len(feats))
for (t, a), n in sorted(cont.items()):
    print(f"  {'área de estudo' if a else 'fora da área':15s} {t:22s} {n}")
