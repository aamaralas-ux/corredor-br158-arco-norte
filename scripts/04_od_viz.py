"""Dados compactos para a visualização O/D do WebGIS (arcos por sub-região, seleção por município, Sankey).

Entrada: data/processed/matriz_od.csv, data/geo/zonas_producao.geojson
Saída:   webgis/data/od_agregado.json
Classificação: ESTIMATIVA (C0) / CENÁRIO (C1–C3) — mesmos dados da matriz O/D do modelo.
"""
import csv, json, os, collections

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROC = os.path.join(ROOT, "data", "processed")
GEO = os.path.join(ROOT, "data", "geo")

CADEIA = [("TIPA", "Rodo + FNS (Palmeirante)"), ("TIPN", "Rodo + FNS (Porto Nacional)"),
          ("Marabá", "Rodo + EFC (Marabá)"), ("Rondonópolis", "Rodo + ferrovia (Rondonópolis)"),
          ("Miritituba", "Rodo + hidrovia (Miritituba)"), ("Rodoviário direto", "Rodoviário direto")]
DESTINO = {"Itaqui/MA": {"nome": "Itaqui (São Luís/MA)", "xy": [-44.37, -2.57]},
           "Barcarena/PA": {"nome": "Barcarena / Vila do Conde (PA)", "xy": [-48.73, -1.58]},
           "Santos/SP": {"nome": "Santos/SP (via Rondonópolis)", "xy": [-54.64, -16.47]}}


def cadeia(alt):
    return next(c for k, c in CADEIA if k in alt)


zonas = {f["properties"]["cod_ibge"]: f for f in json.load(open(os.path.join(GEO, "zonas_producao.geojson"), encoding="utf-8"))["features"]}
# centróide ponderado de cada sub-região (peso = excedente de soja + milho)
acc = collections.defaultdict(lambda: [0.0, 0.0, 0.0])
for f in zonas.values():
    p = f["properties"]
    w = p["soja_excedente_t"] + p["milho_excedente_t"]
    x, y = f["geometry"]["coordinates"]
    a = acc[p["subregiao"]]
    a[0] += x * w; a[1] += y * w; a[2] += w
subreg = {k: [round(v[0] / v[2], 4), round(v[1] / v[2], 4)] for k, v in acc.items() if v[2]}

linhas = []
for r in csv.DictReader(open(os.path.join(PROC, "matriz_od.csv"), encoding="utf-8")):
    t = float(r["toneladas"])
    if t < 1:
        continue
    linhas.append([int(r["cenario"][1]), r["cod_origem"], r["subregiao"], r["destino"], cadeia(r["alternativa"]),
                   r["modal_atual_ou_potencial"], "soja" if r["produto"].startswith("Soja") else "milho", round(t)])

out = {
    "campos": ["cen", "cod", "subregiao", "destino", "cadeia", "modal", "produto", "t"],
    "linhas": linhas,
    "municipios": {c: {"nome": f["properties"]["municipio"] + "/" + f["properties"]["uf"],
                       "subregiao": f["properties"]["subregiao"], "xy": [round(v, 4) for v in f["geometry"]["coordinates"]]}
                   for c, f in zonas.items()},
    "subregioes": subreg,
    "destinos": DESTINO,
    "fonte": "Matriz O/D do modelo (scripts/02_build_model.py) — ESTIMATIVA (C0) / CENÁRIO (C1–C3)",
}
json.dump(out, open(os.path.join(ROOT, "webgis", "data", "od_agregado.json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
print("linhas", len(linhas), "sub-regiões", subreg)
