"""Limites estaduais e rótulos/busca de municípios para o WebGIS (IBGE).

Fontes (API de serviços de dados do IBGE, consultadas em 2026):
  - malha das UFs:        /api/v3/malhas/paises/BR?intrarregiao=UF&qualidade=minima
  - malha municipal/UF:   /api/v3/malhas/estados/{UF}?intrarregiao=municipio&qualidade=minima
  - nomes e UF:           /api/v1/localidades/municipios
  - população (rótulos):  SIDRA, tabela 4709 (Censo 2022, população residente), variável 93
Saídas:
  webgis/data/ufs.geojson               (27 UFs, sigla, nome, ponto do rótulo; geometria simplificada)
  webgis/data/municipios_rotulos.json   ([código, nome, UF, lon, lat, população 2022] por município)
O ponto de cada município é um ponto interno do polígono (representative_point), não a sede urbana.
"""
import gzip, json, os, time, urllib.request
from shapely.geometry import shape, mapping

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, "data", "raw")
OUT = os.path.join(ROOT, "webgis", "data")
API = "https://servicodados.ibge.gov.br/api"
UF = {"11": "RO", "12": "AC", "13": "AM", "14": "RR", "15": "PA", "16": "AP", "17": "TO", "21": "MA", "22": "PI", "23": "CE",
      "24": "RN", "25": "PB", "26": "PE", "27": "AL", "28": "SE", "29": "BA", "31": "MG", "32": "ES", "33": "RJ", "35": "SP",
      "41": "PR", "42": "SC", "43": "RS", "50": "MS", "51": "MT", "52": "GO", "53": "DF"}


def get(url, cache):
    fp = os.path.join(RAW, cache)
    if not os.path.exists(fp):
        for tent in range(4):
            try:
                data = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=120).read()
                break
            except Exception as e:
                print("retry", cache, e); time.sleep(4)
        else:
            raise SystemExit("falhou " + url)
        if data[:2] == b"\x1f\x8b":   # a API do IBGE às vezes responde gzip sem avisar
            data = gzip.decompress(data)
        open(fp, "wb").write(data)
    return json.load(open(fp, encoding="utf-8"))


GEO = "&formato=application/vnd.geo%2Bjson"
nomes = {str(m["id"]): m for m in get(f"{API}/v1/localidades/municipios", "ibge_municipios_nomes.json")}
pop = {r["D1C"]: int(r["V"]) for r in get("https://apisidra.ibge.gov.br/values/t/4709/n6/all/v/93/p/2022",
                                         "sidra_4709_pop2022.json")[1:] if r["V"].isdigit()}
NOME_UF = {}
for m in nomes.values():
    u = (m.get("microrregiao") or {}).get("mesorregiao", {}).get("UF") or m["regiao-imediata"]["regiao-intermediaria"]["UF"]
    NOME_UF[u["sigla"]] = u["nome"]

ufs = []
for f in get(f"{API}/v3/malhas/paises/BR?intrarregiao=UF&qualidade=minima{GEO}", "ibge_malha_ufs_minima.json")["features"]:
    g = shape(f["geometry"])
    sig = UF[f["properties"]["codarea"]]
    pt = g.representative_point()
    ufs.append({"type": "Feature", "properties": {"sigla": sig, "nome": NOME_UF.get(sig, sig), "rotulo": [round(pt.x, 3), round(pt.y, 3)],
                "bbox": [round(v, 3) for v in g.bounds]}, "geometry": mapping(g.simplify(0.01))})
json.dump({"type": "FeatureCollection", "features": ufs}, open(os.path.join(OUT, "ufs.geojson"), "w", encoding="utf-8"),
          ensure_ascii=False, separators=(",", ":"))

muns = []
for cod, sig in UF.items():
    for f in get(f"{API}/v3/malhas/estados/{sig}?intrarregiao=municipio&qualidade=minima{GEO}", f"ibge_malha_mun_{sig}_minima.json")["features"]:
        c = f["properties"]["codarea"]
        pt = shape(f["geometry"]).representative_point()
        m = nomes.get(c)
        if not m:
            continue
        muns.append([c, m["nome"], sig, round(pt.x, 4), round(pt.y, 4), pop.get(c, 0)])
muns.sort(key=lambda r: -r[5])
json.dump({"campos": ["cod", "nome", "uf", "lon", "lat", "pop2022"], "fonte": "IBGE (malhas v3, localidades, SIDRA 4709 — Censo 2022)",
           "municipios": muns}, open(os.path.join(OUT, "municipios_rotulos.json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
print("UFs", len(ufs), "| municípios", len(muns), "| sem população", sum(1 for r in muns if not r[5]))
