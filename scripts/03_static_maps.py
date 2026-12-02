"""Mapas estáticos (SVG) — rede, fluxos por cenário e restrições territoriais.
Sem dependências além da biblioteca padrão. Projeção equiretangular com correção cos(lat).
"""
import json, math, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GEO = os.path.join(ROOT, "data", "geo")
OUT = os.path.join(ROOT, "docs", "mapas")
os.makedirs(OUT, exist_ok=True)

BBOX = (-56.5, -16.8, -43.8, -1.3)   # lon0, lat0, lon1, lat1
W = 1100
K = math.cos(math.radians(-9))
H = int(W * (BBOX[3] - BBOX[1]) / ((BBOX[2] - BBOX[0]) * K))
PAD_R = 410  # legenda


def xy(c):
    x = (c[0] - BBOX[0]) / (BBOX[2] - BBOX[0]) * W
    y = (BBOX[3] - c[1]) / (BBOX[3] - BBOX[1]) * H
    return x, y


def g(name):
    return json.load(open(os.path.join(GEO, name + ".geojson"), encoding="utf-8"))["features"]


def lines(geom):
    if geom["type"] == "LineString":
        return [geom["coordinates"]]
    if geom["type"] == "MultiLineString":
        return geom["coordinates"]
    return []


def polys(geom):
    if geom["type"] == "Polygon":
        return [geom["coordinates"]]
    if geom["type"] == "MultiPolygon":
        return geom["coordinates"]
    return []


def path_d(coords):
    return "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in map(xy, coords))


def poly_svg(geom, **st):
    out = []
    for p in polys(geom):
        d = " ".join(path_d(r) + " Z" for r in p)
        out.append(f'<path d="{d}" fill-rule="evenodd" {attrs(st)}/>')
    return "".join(out)


def line_svg(geom, **st):
    return "".join(f'<path d="{path_d(c)}" fill="none" {attrs(st)}/>' for c in lines(geom) if len(c) > 1)


def attrs(st):
    return " ".join(f'{k.replace("_", "-")}="{v}"' for k, v in st.items())


def text(c, s, size=11, anchor="start", weight="normal", fill="#1d2320", dx=5, dy=4):
    x, y = xy(c)
    return (f'<text x="{x+dx:.1f}" y="{y+dy:.1f}" font-size="{size}" text-anchor="{anchor}" font-weight="{weight}" '
            f'fill="{fill}" stroke="#ffffff" stroke-width="3" paint-order="stroke">{s}</text>')


CITIES = [("Ribeirão Cascalheira", (-51.82, -12.94)), ("Bom Jesus do Araguaia", (-51.50, -12.17)),
          ("Porto Alegre do Norte", (-51.63, -10.87)), ("Vila Rica", (-51.12, -10.01)),
          ("Redenção", (-50.03, -8.03)), ("Conceição do Araguaia", (-49.26, -8.26)),
          ("Colinas do Tocantins", (-48.48, -8.06)), ("Palmeirante", (-47.93, -7.86)),
          ("Porto Nacional", (-48.42, -10.71)), ("Marabá", (-49.12, -5.37)), ("Açailândia", (-47.50, -4.95)),
          ("São Luís / Itaqui", (-44.30, -2.53)), ("Barcarena", (-48.62, -1.51)), ("Miritituba", (-55.95, -4.28)),
          ("Querência", (-52.21, -12.60)), ("Canarana", (-52.27, -13.55)), ("Rondonópolis", (-54.64, -16.47)),
          ("Santarém", (-54.71, -2.44)), ("Confresa", (-51.57, -10.64))]


def frame(title, subtitle, body, legend):
    leg = "".join(f'<g transform="translate({W+20},{110+i*26})">{sym}<text x="36" y="5" font-size="12" fill="#1d2320">{lab}</text></g>'
                  for i, (sym, lab) in enumerate(legend))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W+PAD_R} {H}" width="{W+PAD_R}" height="{H}" font-family="system-ui,Segoe UI,sans-serif">
<rect width="100%" height="100%" fill="#f7f7f4"/>
<clipPath id="c"><rect width="{W}" height="{H}"/></clipPath>
<g clip-path="url(#c)">{body}</g>
<rect x="{W}" y="0" width="{PAD_R}" height="{H}" fill="#ffffff" stroke="#d9ddd6"/>
<text x="{W+20}" y="36" font-size="17" font-weight="700" fill="#1d2320">{title}</text>
<text x="{W+20}" y="58" font-size="11" fill="#5d665f">{subtitle}</text>
{leg}
<text x="{W+20}" y="{H-60}" font-size="10" fill="#5d665f">Fontes: DNIT (SNV 202301B; geometria PNCT), EPL, FUNAI,</text>
<text x="{W+20}" y="{H-46}" font-size="10" fill="#5d665f">ICMBio, IBGE (malhas e PAM 2025), ANTAQ.</text>
<text x="{W+20}" y="{H-32}" font-size="10" fill="#5d665f">Rodovia: modelo; ferrovia: ANTT/SIADE (observado).</text>
<text x="{W+20}" y="{H-14}" font-size="10" fill="#5d665f">Projeção equiretangular — sem escala precisa.</text>
</svg>'''


def base(mun=True, ti=True, uc=False, roads=True):
    b = []
    if mun:
        feats = g("municipios_area_estudo")
        mx = max(f["properties"]["soja_t"] + f["properties"]["milho_t"] for f in feats)
        for f in feats:
            v = (f["properties"]["soja_t"] + f["properties"]["milho_t"]) / mx
            b.append(poly_svg(f["geometry"], fill="#0f6e56", fill_opacity=f"{0.05+0.4*math.sqrt(v):.2f}", stroke="#9aa49c", stroke_width="0.4"))
    if uc:
        for f in g("unidades_conservacao"):
            b.append(poly_svg(f["geometry"], fill="#15803d", fill_opacity="0.15", stroke="#15803d", stroke_width="0.8", stroke_dasharray="3 2"))
    if ti:
        for f in g("terras_indigenas"):
            b.append(poly_svg(f["geometry"], fill="#a16207", fill_opacity="0.18", stroke="#a16207", stroke_width="1"))
    if roads:
        for f in g("rede_rodoviaria"):
            p = f["properties"]
            if p["cenario_min"] > 0:
                continue
            w = 1.6 if p["rodovia"] == "158" else 0.6
            b.append(line_svg(f["geometry"], stroke="#8b938c", stroke_width=w, stroke_dasharray=("none" if p["pavimentada"] else "4 3")))
    return b


def points_and_labels():
    b = []
    for f in g("terminais_portos"):
        p = f["properties"]
        x, y = xy(f["geometry"]["coordinates"])
        col = "#1e40af" if "Porto" in p["tipo"] else "#0f6e56"
        b.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="6" fill="{col}" stroke="#fff" stroke-width="1.5"/>')
    for n, c in CITIES:
        x, y = xy(c)
        b.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="2.2" fill="#1d2320"/>')
        b.append(text(c, n, 10.5))
    return b


def rail(width_by=None, scen=0):
    b = []
    for f in g("rede_ferroviaria"):
        p = f["properties"]
        if width_by:
            v = (p.get("obs_2025_soja_t", 0) or 0) + (p.get("obs_2025_milho_t", 0) or 0)   # observado ANTT 2025 (independe do cenário)
            if v > 0:
                b.append(line_svg(f["geometry"], stroke="#1e40af", stroke_width=f"{width_by(v):.1f}", stroke_opacity="0.85", stroke_linecap="round"))
        b.append(line_svg(f["geometry"], stroke="#1e40af", stroke_width="1.6", stroke_dasharray="6 3"))
    return b


def sym_line(col, w=4, dash="none"):
    return f'<line x1="0" y1="0" x2="28" y2="0" stroke="{col}" stroke-width="{w}" stroke-dasharray="{dash}"/>'


def sym_box(col):
    return f'<rect x="4" y="-7" width="20" height="14" fill="{col}" fill-opacity="0.25" stroke="{col}"/>'


def sym_pt(col):
    return f'<circle cx="14" cy="0" r="6" fill="{col}" stroke="#fff"/>'


# 1) rede
body = base(ti=False) + rail() + points_and_labels()
open(os.path.join(OUT, "mapa_rede_multimodal.svg"), "w").write(frame(
    "Rede multimodal do corredor", "BR-158 · PA-287 · TO-335 · FNS · EFC · portos",
    "".join(body),
    [(sym_line("#8b938c", 2), "Rodovia pavimentada (SNV 202301B)"), (sym_line("#8b938c", 2, "4 3"), "Rodovia não pavimentada"),
     (sym_line("#1e40af", 2, "6 3"), "Ferrovia (FNS / EFC)"), (sym_pt("#0f6e56"), "Terminal ferroviário"),
     (sym_pt("#1e40af"), "Porto / ETC"), (sym_box("#0f6e56"), "Soja+milho 2025 (IBGE)")]))

# 2) fluxos por cenário
roads = g("rede_rodoviaria")
mx = max(max(f["properties"][f"carga_c{s}_t"] for s in range(4)) for f in roads)
wfun = lambda v: 1 + 18 * math.sqrt(v / mx)
for s, nome in [(0, "C0 — Situação atual (ESTIMATIVA)"), (2, "C2 — BR-158 + PA-287/TO-335 + FNS (cenário)"), (3, "C3 — Redistribuição multimodal (CENÁRIO)")]:
    body = base(ti=True, roads=True)
    for f in roads:
        p = f["properties"]
        v = p[f"carga_c{s}_t"]
        if v < 20000 or not (p["cenario_min"] <= s <= p["cenario_max"]):
            continue
        body.append(line_svg(f["geometry"], stroke="#c2410c", stroke_width=f"{wfun(v):.1f}", stroke_opacity="0.8", stroke_linecap="round"))
    body += rail(wfun, s) + points_and_labels()
    open(os.path.join(OUT, f"mapa_fluxos_C{s}.svg"), "w").write(frame(
        "Fluxos de soja e milho", nome, "".join(body),
        [(sym_line("#c2410c", 10), "Fluxo rodoviário (espessura ∝ √t/ano)"), (sym_line("#1e40af", 10), "Ferrovia: soja+milho 2025 (ANTT, observado)"),
         (sym_line("#c2410c", 2), "≈ 0,1 Mt/ano"), (sym_line("#c2410c", 1 + 18 * math.sqrt(5e6 / mx)), "5 Mt/ano"),
         (sym_box("#a16207"), "Terra Indígena (FUNAI)"), (sym_pt("#1e40af"), "Porto / ETC")]))

# 3) restrições
body = base(mun=False, ti=True, uc=True, roads=True) + rail() + points_and_labels()
for f in g("terras_indigenas"):
    p = f["properties"]
    if p["nome"] in ("Maraiwatsede", "Pimentel Barbosa", "Urubu Branco", "Parque do Xingu", "Kayapó", "Las Casas", "Capoto/Jarina", "Kapôt Nhinore", "Parque do Araguaia"):
        cs = [c for poly in polys(f["geometry"]) for c in poly[0]]
        cx = sum(c[0] for c in cs) / len(cs)
        cy = sum(c[1] for c in cs) / len(cs)
        body.append(text((cx, cy), "TI " + p["nome"], 10, "middle", "600", "#7c4a03", 0, 0))
for f in roads:
    p = f["properties"]
    if p["id"].startswith("C1_LOTE"):
        body.append(line_svg(f["geometry"], stroke="#b91c1c", stroke_width="3"))
open(os.path.join(OUT, "mapa_restricoes_territoriais.svg"), "w").write(frame(
    "Restrições e interferências", "Infraestrutura × território × ambiente", "".join(body),
    [(sym_box("#a16207"), "Terra Indígena (FUNAI)"), (sym_box("#15803d"), "Unidade de Conservação (ICMBio)"),
     (sym_line("#b91c1c", 3), "Contorno TI Marãiwatsédé (DNIT, 195,42 km)"),
     (sym_line("#8b938c", 2, "4 3"), "Rodovia não pavimentada"), (sym_line("#1e40af", 2, "6 3"), "Ferrovia")]))
print("mapas:", sorted(os.listdir(OUT)))
