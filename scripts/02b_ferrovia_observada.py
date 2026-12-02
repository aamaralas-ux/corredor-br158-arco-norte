"""Fluxo ferroviário OBSERVADO (ANTT/SIADE) sobre a rede FNS/EFC — substitui o fluxo ferroviário modelado no mapa.

Entradas:
  docs/referencias/D02_ANTT_SIADE_Producao_OD_{2023,2024,2025}.csv   (ANTT/SIADE, TU por estação O/D, mensal)
  docs/referencias/D05_ANTT_Declaracao_Rede_2025_FNSTN.xlsx          (km oficial dos pátios; capacidade por trecho)
  data/geo/rede_ferroviaria.geojson (gerado por 02_build_model.py)   (links ferroviários; ids F*/FSEAM*)

Método:
  1. Registros da ferrovia FNSTN (inclui fluxos que seguem pela EFC até Ponta da Madeira/Itaqui; os registros
     da EFC não são somados, para não contar em dobro).
  2. Estações da FNSTN posicionadas por referência linear: km oficial (Declaração de Rede 2025) ÷ 722,5 km ×
     comprimento da geometria EPL Açailândia→Porto Nacional. Estações da EFC/São Luís e do ramal Suzano:
     nó da rede mais próximo de uma coordenada de referência (APROXIMADA).
  3. Cada par O/D é roteado pelo caminho mínimo da rede ferroviária; TU somadas por link, ano e grupo de produto.
  4. Capacidade (pares de trens/dia instalada/vinculada/ociosa) anexada a cada link da FNSTN pelo km oficial.

Saídas:
  data/geo/rede_ferroviaria.geojson (acrescenta campos obs_*; mantém os campos do modelo)
  data/geo/estacoes_ferroviarias.geojson
  data/processed/ferrovia_observada_od.csv, ferrovia_observada_estacoes_mensal.csv
Classificação: DADO OBSERVADO (TU) · DADO OFICIAL (capacidade, km) · ESTIMATIVA (posição das estações não-FNSTN).
"""
import csv, collections, importlib.util, json, os
import openpyxl
from shapely.geometry import LineString, Point, mapping
from shapely.ops import linemerge

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REF = os.path.join(ROOT, "docs", "referencias")
GEO = os.path.join(ROOT, "data", "geo")
PROC = os.path.join(ROOT, "data", "processed")
ANOS = ("2023", "2024", "2025")

spec = importlib.util.spec_from_file_location("m", os.path.join(ROOT, "scripts", "02_build_model.py"))
M = importlib.util.module_from_spec(spec)
spec.loader.exec_module(M)

GRUPO = [("Soja", "soja"), ("Milho", "milho"), ("Farelo", "farelo"), ("Celulose", "celulose"),
         ("Potássio", "fertilizantes"), ("Fosfato", "fertilizantes"), ("Adubo", "fertilizantes"), ("adubos", "fertilizantes"),
         ("Diesel", "combustiveis"), ("Gasolina", "combustiveis"), ("Álcool", "combustiveis"), ("Biodiesel", "combustiveis"),
         ("Comb", "combustiveis")]


def grupo(merc):
    for k, g in GRUPO:
        if k.lower() in merc.lower():
            return g
    return "outros"


def num(s):
    return float(s.replace(".", "").replace(",", ".")) if s else 0.0


# ---------------------------------------------------------------- rede e referência linear da FNSTN
rail = M.build_rail()
comp = rail.components()
main = collections.Counter(comp.values()).most_common(1)[0][0]
inmain = lambda n: comp.get(n) == main
ACA = rail.nearest((-47.50, -4.95), lambda n: inmain(n) and any(rail.links[e[1]]["cod"] in ("FNS", "EFC") for e in rail.adj[n]))
PNA = rail.nearest((-48.42, -10.17), inmain)
_, prev = rail.dijkstra(ACA, lambda l: l["ext"] if l["cod"] in ("FNS",) or l["linha"] == "costura topológica" else None)
tronco = M.Graph.path(prev, ACA, PNA)
coords = []
for lid, fwd in tronco:
    c = rail.links[lid]["coords"] if fwd else rail.links[lid]["coords"][::-1]
    coords.extend(c if not coords else c[1:])
LINHA = LineString(coords)
L_GEOM = M.line_km(coords)
KM_OFICIAL_TOTAL = 722.5
print(f"tronco FNSTN na geometria EPL: {L_GEOM:.1f} km (oficial {KM_OFICIAL_TOTAL} km)")


def ponto_km(km):
    frac = km / KM_OFICIAL_TOTAL
    return LINHA.interpolate(frac, normalized=True)


def km_de(pt):
    return LINHA.project(Point(pt), normalized=True) * KM_OFICIAL_TOTAL


# pátios e capacidade (Declaração de Rede 2025)
wb = openpyxl.load_workbook(os.path.join(REF, "D05_ANTT_Declaracao_Rede_2025_FNSTN.xlsx"), data_only=True, read_only=True)
PATIOS = {}
for r in wb["Pátios"].iter_rows(values_only=True):
    if r and r[0] == "FNSTN" and "Açailândia - Porto Nacional" in str(r[8]):
        PATIOS[r[2]] = float(str(r[8]).split("km ")[1].rstrip(")").replace(",", "."))
PATIOS["Açailândia"] = 0.0
PATIOS["Porto Nacional"] = KM_OFICIAL_TOTAL
SEGS = []
for r in list(wb["Entre Pátios"].iter_rows(values_only=True))[3:]:
    if r and r[0] == "FNSTN" and r[2] == "Açailândia - Porto Nacional":
        ka = float(r[3].split("km ")[1].replace(",", "."))
        kb = float(r[4].split("km ")[1].replace(",", "."))
        SEGS.append(dict(a=r[3].split(" (")[0], b=r[4].split(" (")[0], ka=ka, kb=kb,
                         inst=r[27], vinc=r[29], ocio=r[31]))

# estações: FNSTN por km oficial; demais por coordenada de referência (aproximada)
REF_XY = {
    "Ponta da Madeira Pêra do Píer": (-44.37, -2.57), "Ponta da Madeira": (-44.37, -2.57),
    "Itaqui Base Combustível": (-44.366956, -2.573683), "Pátio Esso": (-44.27, -2.60),
    "Suzano": (-47.561536, -5.420939), "Marabá": (-49.098308, -5.396947),
    "Alvorada": (-49.12, -12.48), "Campinorte": (-49.15, -14.31),
}
EST = {}
for nome, km in PATIOS.items():
    p = ponto_km(km)
    EST[nome] = dict(xy=(p.x, p.y), no=rail.nearest((p.x, p.y), inmain), km=km, metodo="km oficial ANTT (referência linear)")
OFICIAIS = {"Itaqui Base Combustível", "Suzano", "Marabá"}   # coordenadas das camadas DNIT/EPL (pátios/terminais)
for nome, xy in REF_XY.items():
    EST[nome] = dict(xy=xy, no=rail.nearest(xy, inmain), km=None,
                     metodo="coordenada oficial DNIT/EPL (pátio/terminal)" if nome in OFICIAIS else "coordenada de referência (APROXIMADA)")
for e in EST.values():
    e["xy"] = rail.xy[e["no"]]

# ---------------------------------------------------------------- fluxos observados
od = collections.defaultdict(float)
mensal = collections.defaultdict(float)
for ano in ANOS:
    for r in csv.DictReader(open(os.path.join(REF, f"D02_ANTT_SIADE_Producao_OD_{ano}.csv"), encoding="latin-1"), delimiter=";"):
        if r["Ferrovia"] != "FNSTN":
            continue
        g = grupo(r["Mercadoria_ANTT"])
        t = num(r["TU"])
        od[(ano, r["Estacao_Origem"], r["Estacao_Destino"], g)] += t
        mensal[(ano, r["Mes_Ano"][:2], r["Estacao_Origem"], r["Estacao_Destino"], g)] += t

cache, sem_rota = {}, collections.defaultdict(float)
carga = collections.defaultdict(lambda: collections.defaultdict(float))     # lid -> (ano, grupo) -> t
sentido = collections.defaultdict(lambda: collections.defaultdict(float))  # lid -> ano -> +/- t
orig_link = collections.defaultdict(lambda: collections.defaultdict(float))
for (ano, o, d, g), t in od.items():
    if o not in EST or d not in EST:
        sem_rota[(o, d)] += t
        continue
    k = (o, d)
    if k not in cache:
        _, pv = rail.dijkstra(EST[o]["no"], lambda l: l["ext"])
        cache[k] = M.Graph.path(pv, EST[o]["no"], EST[d]["no"]) or []
    for lid, fwd in cache[k]:
        carga[lid][(ano, g)] += t
        carga[lid][(ano, "total")] += t
        sentido[lid][ano] += t if fwd else -t
        orig_link[lid][(ano, f"{o} → {d}")] += t
if sem_rota:
    print("sem rota (estação desconhecida):", {k: round(v) for k, v in sem_rota.items()})

# ---------------------------------------------------------------- saída: enriquecer rede_ferroviaria.geojson
gj = json.load(open(os.path.join(GEO, "rede_ferroviaria.geojson"), encoding="utf-8"))
GRUPOS = ("soja", "milho", "farelo", "fertilizantes", "combustiveis", "celulose", "outros")
for f in gj["features"]:
    p = f["properties"]
    lid = p["id"]
    for ano in ANOS:
        p[f"obs_{ano}_t"] = round(carga[lid].get((ano, "total"), 0))
        for g in GRUPOS:
            v = round(carga[lid].get((ano, g), 0))
            if v:
                p[f"obs_{ano}_{g}_t"] = v
        p[f"obs_sentido_{ano}"] = 1 if sentido[lid][ano] >= 0 else -1
        top = sorted(((k[1], v) for k, v in orig_link[lid].items() if k[0] == ano), key=lambda x: -x[1])[:5]
        p[f"obs_pares_{ano}"] = "; ".join(f"{n} (" + f"{v/1e3:,.0f}".replace(",", ".") + " mil t)" for n, v in top)
    # capacidade oficial (FNSTN) pelo km do ponto médio do link
    if p["ferrovia"] == "FNS" and LINHA.distance(LineString(f["geometry"]["coordinates"])) < 0.02:
        mid = LineString(f["geometry"]["coordinates"]).interpolate(0.5, normalized=True)
        km = km_de((mid.x, mid.y))
        s = next((s for s in SEGS if s["ka"] <= km <= s["kb"]), None)
        if s and km <= KM_OFICIAL_TOTAL - 0.5:
            p.update(km_oficial_aprox=round(km, 1), segmento_antt=f"{s['a']} (km {s['ka']:g}) – {s['b']} (km {s['kb']:g})",
                     cap_instalada_trens_dia=round(s["inst"], 2), cap_vinculada_trens_dia=round(s["vinc"], 2),
                     cap_ociosa_trens_dia=round(s["ocio"], 2),
                     cap_uso_pct=round(100 * s["vinc"] / s["inst"], 1),
                     fonte_capacidade="ANTT, Declaração de Rede 2025 FNSTN (aba Entre Pátios) — DADO OFICIAL")
    p["fonte_fluxo_observado"] = "ANTT/SIADE Produção Origem-Destino 2023–2025 (ferrovia FNSTN) — DADO OBSERVADO"
json.dump(gj, open(os.path.join(GEO, "rede_ferroviaria.geojson"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))

# estações
tot_est = collections.defaultdict(lambda: collections.defaultdict(float))
for (ano, o, d, g), t in od.items():
    tot_est[o][(ano, "saida")] += t
    tot_est[d][(ano, "entrada")] += t
    tot_est[o][(ano, f"saida_{g}")] += t
    tot_est[d][(ano, f"entrada_{g}")] += t
serie = collections.defaultdict(dict)
for (ano, mes, o, d, g), t in mensal.items():
    serie[o][f"{ano}-{mes}"] = serie[o].get(f"{ano}-{mes}", 0) + t
efe = []
for nome, e in EST.items():
    if nome not in tot_est:
        continue
    pr = dict(nome=nome, metodo_localizacao=e["metodo"], km_oficial=e["km"],
              fonte="ANTT/SIADE Produção Origem-Destino (FNSTN)", classificacao="DADO OBSERVADO")
    for (ano, k), v in sorted(tot_est[nome].items()):
        pr[f"{k}_{ano}_t"] = round(v)
    pr["serie_mensal_saida_t"] = json.dumps({k: round(v) for k, v in sorted(serie[nome].items())})
    efe.append(dict(type="Feature", geometry=mapping(Point(e["xy"])), properties=pr))
json.dump({"type": "FeatureCollection", "features": efe}, open(os.path.join(GEO, "estacoes_ferroviarias.geojson"), "w", encoding="utf-8"), ensure_ascii=False)

with open(os.path.join(PROC, "ferrovia_observada_od.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["ano", "estacao_origem", "estacao_destino", "grupo_produto", "toneladas_uteis", "distancia_rede_km", "fonte", "classificacao"])
    for (ano, o, d, g), t in sorted(od.items(), key=lambda x: (x[0][0], -x[1])):
        dist = sum(rail.links[l]["ext"] for l, _ in cache.get((o, d), [])) if (o, d) in cache else ""
        w.writerow([ano, o, d, g, round(t), round(dist) if dist != "" else "", "ANTT/SIADE", "DADO OBSERVADO"])
with open(os.path.join(PROC, "ferrovia_observada_estacoes_mensal.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["ano", "mes", "estacao_origem", "estacao_destino", "grupo_produto", "toneladas_uteis", "fonte", "classificacao"])
    for (ano, mes, o, d, g), t in sorted(mensal.items()):
        w.writerow([ano, mes, o, d, g, round(t), "ANTT/SIADE", "DADO OBSERVADO"])

for ano in ANOS:
    s = sum(v for (a, o, d, g), v in od.items() if a == ano and o == "Palmeirante")
    e = sum(v for (a, o, d, g), v in od.items() if a == ano and d == "Palmeirante")
    print(f"{ano}: Palmeirante saída {s/1e6:.2f} Mt · entrada {e/1e6:.2f} Mt · FNSTN total {sum(v for k, v in od.items() if k[0]==ano)/1e6:.2f} Mt")
print("km Palmeirante (oficial):", PATIOS.get("Palmeirante"))
