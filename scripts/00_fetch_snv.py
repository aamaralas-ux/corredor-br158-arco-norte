"""Baixa a geometria do SNV (DNIT) na MESMA versão da planilha de tráfego (SNV 202301B), para MT, PA, TO,
MA e GO, em páginas (WFS 1.0.0 + startIndex), simplificando cada feição (tolerância 0,0005° ≈ 55 m).
A camada vgeo:vw_snv_rod guarda todas as versões históricas do SNV; o filtro Versao_SNV garante junção 1:1.
Saída: data/raw/dnit_snv_geom_simplificada.geojson"""
import json, os, time, urllib.parse, urllib.request
from shapely.geometry import shape, mapping
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "data", "raw", "dnit_snv_geom_simplificada.geojson")
BASE = "https://servicos.dnit.gov.br/dnitgeo/geoserver/ows"
VERSAO = "202301B"
PAGE = 300
feats = []
for uf in ("MT", "PA", "TO", "MA", "GO"):
    start = 0
    while True:
        q = {"service": "WFS", "version": "1.0.0", "request": "GetFeature", "typeName": "vgeo:vw_snv_rod",
             "outputFormat": "application/json", "maxFeatures": str(PAGE), "startIndex": str(start), "sortBy": "id_snv",
             "CQL_FILTER": f"Versao_SNV='{VERSAO}' AND Unidade_Federacao='{uf}'"}
        url = BASE + "?" + urllib.parse.urlencode(q)
        for tent in range(5):
            try:
                d = json.load(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=300))
                break
            except Exception as e:
                print("retry", uf, start, e, flush=True); time.sleep(5)
        else:
            raise SystemExit(f"falhou {uf} {start}")
        fs = d.get("features", [])
        for f in fs:
            if f["geometry"]:
                f["geometry"] = mapping(shape(f["geometry"]).simplify(0.0005))
            feats.append(f)
        print(uf, start, len(fs), d.get("totalFeatures"), flush=True)
        if len(fs) < PAGE:
            break
        start += PAGE
json.dump({"type": "FeatureCollection", "features": feats}, open(OUT, "w"), ensure_ascii=False)
print("ok", len(feats))
