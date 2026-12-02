"""Etapas 1, 3, 8, 9 e 10 — Rede multimodal, fluxos, cenários, matriz OD e criticidade.

Modelo de 4 etapas simplificado (inspirado em Visum, sem pretensão de substituí-lo):
  1. Geração: excedente de soja/milho por município (IBGE/PAM 2025 × EXCEDENTE).
  2. Distribuição/escolha: cada zona escolhe entre cadeias logísticas (rodo direto,
     rodo+ferro, rodo+hidro) por logit multinomial sobre custo generalizado (R$/t).
  3. Alocação: tudo-ou-nada no caminho de menor custo da rede de simulação (geometria/topologia do
     PNCT/DNIT 2023 usada só como esqueleto; superfície federal: DNIT SNV 202607A; tráfego: VMDa do PNCT 2023)
     (rodovia) e da rede EPL/DNIT (ferrovia).
  4. Cenários: alterações explícitas na rede (C1, C2) e nos custos (C3).

A associação carga ↔ BR-158 é RESULTADO do caminho mínimo, não premissa geográfica.
"""
import csv, heapq, json, math, os, sys, collections
from shapely.geometry import shape, Point, LineString, mapping
from shapely.ops import unary_union
from shapely.strtree import STRtree

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import params as P

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, "data", "raw")
PROC = os.path.join(ROOT, "data", "processed")
GEO = os.path.join(ROOT, "data", "geo")
os.makedirs(GEO, exist_ok=True)


def hav(a, b):
    lon1, lat1, lon2, lat2 = map(math.radians, (a[0], a[1], b[0], b[1]))
    h = math.sin((lat2 - lat1) / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin((lon2 - lon1) / 2) ** 2
    return 6371.0 * 2 * math.asin(math.sqrt(h))


def line_km(coords):
    return sum(hav(coords[i], coords[i + 1]) for i in range(len(coords) - 1))


def flat_coords(geom):
    if geom["type"] == "LineString":
        return [list(c[:2]) for c in geom["coordinates"]]
    out = []
    for part in geom["coordinates"]:
        if out and part and tuple(part[0]) != tuple(out[-1]):
            out.extend(part)
        else:
            out.extend(part if not out else part[1:])
    return [list(c[:2]) for c in out]


def load(name):
    return json.load(open(os.path.join(RAW, name), encoding="utf-8"))


# ------------------------------------------------------------------ camadas base
TI_FEATS = load("funai_tis.json")["features"]
TI_GEOMS = [shape(f["geometry"]).buffer(0) for f in TI_FEATS]
TI_NAMES = [f["properties"]["terrai_nome"] for f in TI_FEATS]
MARAI = TI_GEOMS[TI_NAMES.index("Maraiwatsede")]
UC_FEATS = load("dnit_vw_icmbio_unid_conserv.json")["features"]
UC_GEOMS = [shape(f["geometry"]).buffer(0) if f["geometry"] else None for f in UC_FEATS]


# ------------------------------------------------------------------ grafo genérico
class Graph:
    def __init__(self, prec):
        self.prec = prec
        self.adj = collections.defaultdict(list)   # node -> [(nbr, link_id, forward)]
        self.links = {}                             # link_id -> dict
        self.xy = {}

    def key(self, c):
        return (round(c[0], self.prec), round(c[1], self.prec))

    def add(self, lid, coords, **attr):
        a, b = self.key(coords[0]), self.key(coords[-1])
        if a == b:
            return
        self.xy[a], self.xy[b] = coords[0], coords[-1]
        attr.update(id=lid, a=a, b=b, coords=coords)
        self.links[lid] = attr
        self.adj[a].append((b, lid, True))
        self.adj[b].append((a, lid, False))

    def remove(self, lid):
        l = self.links.pop(lid)
        self.adj[l["a"]] = [e for e in self.adj[l["a"]] if e[1] != lid]
        self.adj[l["b"]] = [e for e in self.adj[l["b"]] if e[1] != lid]

    def nearest(self, pt, filt=None):
        best, bd = None, 1e18
        for n, c in self.xy.items():
            if filt and not filt(n):
                continue
            d = (c[0] - pt[0]) ** 2 + (c[1] - pt[1]) ** 2
            if d < bd:
                best, bd = n, d
        return best

    def dijkstra(self, src, costf):
        dist, prev = {src: 0.0}, {}
        pq = [(0.0, src)]
        while pq:
            d, u = heapq.heappop(pq)
            if d > dist.get(u, 1e18):
                continue
            for v, lid, fwd in self.adj[u]:
                c = costf(self.links[lid])
                if c is None:
                    continue
                nd = d + c
                if nd < dist.get(v, 1e18):
                    dist[v], prev[v] = nd, (u, lid, fwd)
                    heapq.heappush(pq, (nd, v))
        return dist, prev

    @staticmethod
    def path(prev, src, dst):
        out, n = [], dst
        while n != src:
            if n not in prev:
                return None
            u, lid, fwd = prev[n]
            out.append((lid, fwd))
            n = u
        return out[::-1]

    def components(self):
        seen, comp = {}, 0
        for n in list(self.adj):
            if n in seen:
                continue
            comp += 1
            st = [n]
            seen[n] = comp
            while st:
                u = st.pop()
                for v, _, _ in self.adj[u]:
                    if v not in seen:
                        seen[v] = comp
                        st.append(v)
        return seen


# ------------------------------------------------------------------ rede rodoviária
# Esqueleto geométrico/topológico: links do PNCT 2023 (inclui rodovias estaduais e conectores).
# Atributos federais, associados por scripts/02a_trafego_snv.py (data/processed/rede_link_vmda_snv.csv):
#   SUPERFÍCIE e OBRAS: SNV 202607A (vigente); federal planejada (PLA) sobre estadual usa a superfície estadual coincidente.
#   TRÁFEGO: VMDa do PNCT 2023 (DNIT, geoserviço público), associado ao trecho SNV 202607A.
PAV_SNV = {"PAV", "DUP", "EOD"}
NPAV_SNV = {"N_PAV", "LEN", "IMP", "EOP", "EOI", "TRV"}   # TRV (travessia): mantém o tratamento do SNV 202301B


def load_snv_lookup():
    fp = os.path.join(PROC, "rede_link_vmda_snv.csv")
    if not os.path.exists(fp):
        raise SystemExit("rode antes: python3 scripts/02a_trafego_snv.py")
    return {r["link"]: r for r in csv.DictReader(open(fp, encoding="utf-8"))}


def build_road():
    g = Graph(3)
    snv = load_snv_lookup()
    for f in load("dnit_pnct2023_full.json")["features"]:
        p = f["properties"]
        if not f["geometry"]:
            continue
        coords = flat_coords(f["geometry"])
        tipo = p["Tipo_Link"]
        ext = p["Extensao"] or line_km(coords)
        vel = p["Velocidade_Via"] or 60
        if tipo == "Conector" or vel >= 999:
            vel = P.VEL_CONECTOR
        lid = f"R{p['id_pnct']}"
        m = snv.get(lid)
        num = lambda v: int(v) if v not in (None, "") else None
        pav = p["Classificacao"] != "Não Pavimentada"
        sup = (m["superficie_fisica"] or None) if m else None
        if sup in PAV_SNV:
            pav = True
        elif sup in NPAV_SNV:
            pav = False
        g.add(lid, coords, modo="rodo", tipo=tipo, cod=p["Codigo_BR"],
              uf=p["Unidade_Federacao"], ext=ext, vel=vel, pav=pav,
              vmda=num(m["vmda_total"]) if m else None,
              vmda_cresc=num(m["vmda_crescente"]) if m else None, vmda_decr=num(m["vmda_decrescente"]) if m else None,
              snv=m["codigo_snv"] if m else None, sup_snv=sup, obra_snv=(m["obra"] or None) if m else None,
              classif=(f"SNV 202607A: {sup}" + (f" (obra: {m['obra']})" if m["obra"] else "") if m
                       else (p["Classificacao"] or "estadual/conector (sem SNV)")),
              fonte=("Geometria: DNIT/PNCT 2023 (esqueleto); superfície/obras: DNIT SNV 202607A "
                     f"({m['codigo_snv']}); tráfego: DNIT PNCT 2023" if m
                     else "Geometria e superfície: DNIT/PNCT 2023 (trecho sem correspondente federal no SNV; sem VMDa)"),
              cenario_min=0)
    return g


def road_cost(l, scen):
    if scen < l.get("cenario_min", 0) or scen > l.get("cenario_max", 99):
        return None
    c = l["ext"] * P.CUSTO_ROD_PAV * (1 if l["pav"] else P.FATOR_NAO_PAV)
    if l["tipo"] == "Travessia":
        c += P.CUSTO_BALSA
    return c


def road_time(l):
    return l["ext"] / max(l["vel"], 5) + (1.0 if l["tipo"] == "Travessia" else 0)


# ------------------------------------------------------------------ intervenções por cenário
def apply_interventions(g):
    """Adiciona/retira links com janelas de cenário (cenario_min/cenario_max)."""
    log = []
    # C1: contorno da TI Marãiwatsédé (geometria oficial DNIT Obras Diretas, lotes A e B)
    for f in load("dnit_OBRAS_DIRETAS.json")["features"]:
        pr = f["properties"]
        if pr["BR"] != "BR-158":
            continue
        parts = f["geometry"]["coordinates"] if f["geometry"]["type"] == "MultiLineString" else [f["geometry"]["coordinates"]]
        coords = flat_coords(f["geometry"])
        # conecta extremidades à rede existente (nó mais próximo da BR-158/MT)
        near = lambda c: g.nearest(c, lambda n: any(g.links[e[1]]["cod"] == "158" for e in g.adj[n]))
        na, nb = near(coords[0]), near(coords[-1])
        coords = [list(g.xy[na])] + coords + [list(g.xy[nb])]
        g.add(f"C1_LOTE{pr['LOTE']}", coords, modo="rodo", tipo="Rodovia", cod="158", uf="MT",
              ext=pr["EXTENSÃO"], vel=P.VEL_NOVA_PAV, pav=True, vmda=None, classif="Projeto",
              fonte=f"DNIT Obras Diretas contrato {pr['CONTRATO']} ({pr['OBJETO_RES']}); extensão oficial {pr['EXTENSÃO']} km",
              cenario_min=1)
        log.append(("C1", f"Contorno TI Marãiwatsédé Lote {pr['LOTE']}", pr["EXTENSÃO"], "DADO OFICIAL (extensão contratual DNIT)"))
    # C1: trecho atual dentro da TI deixa de ser usado (HIPÓTESE: tráfego desviado ao contorno)
    for lid, l in list(g.links.items()):
        if l["cod"] == "158" and l["uf"] == "MT" and LineString(l["coords"]).intersects(MARAI):
            l["cenario_max"] = 0
            log.append(("C1", f"Traçado atual BR-158 na TI ({lid}) removido da rede", l["ext"], "HIPÓTESE"))
    # C1: demais trechos não pavimentados da BR-158/MT passam a pavimentados
    for lid, l in list(g.links.items()):
        if l["cod"] == "158" and l["uf"] == "MT" and not l["pav"] and l.get("cenario_max", 99) > 0 and not lid.startswith("C1_"):
            nl = dict(l); nl.update(pav=True, vel=P.VEL_NOVA_PAV, cenario_min=1, classif="Pavimentação (cenário)")
            l["cenario_max"] = 0
            g.add(lid + "_C1", l["coords"], **{k: v for k, v in nl.items() if k not in ("id", "a", "b", "coords")})
            log.append(("C1", f"Pavimentação BR-158/MT ({lid})", l["ext"], "CENÁRIO"))
    # C2: pavimentação do trecho não pavimentado da PA-287 e travessia do Araguaia
    for lid, l in list(g.links.items()):
        if l["cod"] == "287" and l["uf"] == "PA" and not l["pav"]:
            nl = dict(l); nl.update(pav=True, vel=P.VEL_NOVA_PAV, cenario_min=2, classif="Pavimentação (cenário)")
            l["cenario_max"] = 1
            g.add(lid + "_C2", l["coords"], **{k: v for k, v in nl.items() if k not in ("id", "a", "b", "coords")})
            log.append(("C2", f"Pavimentação PA-287 ({lid})", l["ext"], "CENÁRIO"))
    # Travessia do Araguaia Conceição do Araguaia/PA ↔ Couto Magalhães/TO.
    # Na rede PNCT 2023 ela aparece como links PA-447 (R15460) e TO-336 (R15444),
    # não pavimentados, 30 km/h, tipo 'Rodovia'. A base não informa se há ponte ou
    # balsa; tratamos como travessia a confirmar (provável balsa) no C0–C1 e como
    # ponte + pavimento no C2 (CENÁRIO).
    for lid in ("R15460", "R15444"):
        l = g.links[lid]
        l.update(tipo="Travessia", classif="Travessia do Araguaia (balsa? a confirmar) — PNCT: não pavimentada",
                 cod="PA-447/TO-336", cenario_max=1)
        nl = {k: v for k, v in l.items() if k not in ("id", "a", "b", "coords")}
        nl.update(tipo="Rodovia", pav=True, vel=P.VEL_NOVA_PAV, cenario_min=2, cenario_max=99,
                  classif="Ponte + pavimentação (cenário)")
        g.add(lid + "_C2", l["coords"], **nl)
        log.append(("C2", f"Travessia Araguaia Conceição–Couto Magalhães: ponte/pavimento ({lid})", l["ext"], "CENÁRIO"))
    return log


# ------------------------------------------------------------------ rede ferroviária (EPL/DNIT)
def build_rail():
    g = Graph(2)
    for i, f in enumerate(load("dnit_vw_epl_ferrovias.json")["features"]):
        p = f["properties"]
        if p["Concessionaria"] not in ("FNS", "EFC", "FTL") or not f["geometry"]:
            continue
        if p["Bitola"] == "Métrica":   # incompatível com FNS/EFC (bitola larga)
            continue
        coords = flat_coords(f["geometry"])
        op = {"FNS": "VLI (FNS tramo norte) / Rumo Malha Central (FNS tramo central)",
              "EFC": "Vale (Estrada de Ferro Carajás)", "FTL": "FTL (Transnordestina Logística)"}[p["Concessionaria"]]
        g.add(f"F{p['id_ferrovia']}", coords, modo="ferro", tipo="Ferrovia", cod=p["Concessionaria"],
              linha=p["Linha"], uf=p["Unidade_Federacao"], ext=line_km(coords), vel=P.VEL_FERRO,
              operador=op, bitola=p["Bitola"], fonte="DNIT/EPL (vw_epl_ferrovias)")
    # Costura topológica: a base EPL tem pequenas descontinuidades entre feições
    # (ex.: FNS em -8,77°; FNS×EFC em Açailândia). Nós de grau 1 são ligados ao nó
    # mais próximo de outra feição se a distância for < 8 km.
    deg = collections.Counter()
    for l in g.links.values():
        deg[l["a"]] += 1
        deg[l["b"]] += 1
    k = 0
    for n, d in list(deg.items()):
        if d != 1:
            continue
        own = {l["id"] for l in g.links.values() if n in (l["a"], l["b"])}
        best, bd = None, 8.0
        for m, c in g.xy.items():
            if m == n or any(e[1] in own for e in g.adj[m]):
                continue
            dk = hav(g.xy[n], c)
            if dk < bd:
                best, bd = m, dk
        if best:
            k += 1
            src = g.links[next(iter(own))]
            g.add(f"FSEAM{k}", [list(g.xy[n]), list(g.xy[best])], modo="ferro", tipo="Ferrovia", cod=src["cod"],
                  linha="costura topológica", uf=src["uf"], ext=bd, vel=P.VEL_FERRO, operador=src["operador"],
                  bitola=src["bitola"], fonte="Costura topológica (descontinuidade da base EPL)")
    return g


# Terminais/destinos. Coordenadas: ANTAQ quando disponível; demais = APROXIMADAS
# (projeção de referência municipal sobre a ferrovia), sinalizadas em 'precisao'.
TERMINAIS = [
    dict(id="TIPA", nome="Terminal Integrador de Palmeirante (VLI)", mun="Palmeirante/TO", ref=(-48.22807791, -8.07342207),
         tipo="Terminal rodoferroviário", operador="VLI", precisao="oficial — DNIT/EPL vw_epl_terminais (id 352); coincide com o km 451 da ANTT",
         dado="Capacidade de carregamento 20.000 t/dia (ANTT, Declaração de Rede 2025). Movimentação 4,3 Mt (2024) e armazenagem 240 mil t (VLI, 2025). Saída observada da estação Palmeirante: 4,44 / 5,87 / 4,79 Mt (2023/24/25, ANTT/SIADE)."),
    dict(id="TIPN", nome="Terminal Integrador de Porto Nacional (VLI)", mun="Porto Nacional/TO", ref=(-48.556838, -10.206488),
         tipo="Terminal rodoferroviário", operador="VLI", precisao="oficial — DNIT/EPL vw_epl_terminais (id 387)",
         dado="Capacidade de carregamento 14.688 t/dia soja/milho (ANTT, Declaração de Rede 2025)."),
    dict(id="ACA", nome="Pátio de Açailândia (FNS × EFC)", mun="Açailândia/MA", ref=(-47.41566, -4.91691),
         tipo="Entroncamento ferroviário", operador="VLI/Vale", precisao="oficial — DNIT/EPL vw_epl_patios (QAL)", dado="Interconexão FNS–EFC."),
    dict(id="MAB", nome="Marabá (EFC) — carregamento de grãos POTENCIAL", mun="Marabá/PA", ref=(-49.098308, -5.396947),
         tipo="Terminal potencial", operador="—", precisao="oficial (pátio QMA) — DNIT/EPL vw_epl_patios",
         dado="Não foi confirmada operação regular de grãos no EFC em Marabá — tratado como HIPÓTESE (só no C3)."),
]
PORTO_ITAQUI = (-44.369722, -2.568611)       # ANTAQ (vw_antaq_portos)
BARCARENA = (-48.75, -1.53)                   # Vila do Conde — aproximada
MIRITITUBA = (-55.953933, -4.279405)          # ANTAQ, Estação Cianport Miritituba
SANTAREM = (-54.737499, -2.415)               # ANTAQ
RONDONOPOLIS = (-54.64, -16.47)               # aproximada (terminal Rumo)
SANTOS = (-46.33, -23.96)                     # aproximada


def main():
    road = build_road()
    comp = road.components()
    print("rodo: links", len(road.links), "componentes", len(set(comp.values())))
    ilog = apply_interventions(road)
    rail = build_rail()
    rcomp = rail.components()
    print("ferro: links", len(rail.links), "componentes", len(set(rcomp.values())))

    # nós de terminais
    rodo_main = collections.Counter(comp.values()).most_common(1)[0][0]
    main_road = lambda n: comp.get(n) == rodo_main
    rail_main = collections.Counter(rcomp.values()).most_common(1)[0][0]
    main_rail = lambda n: rcomp.get(n) == rail_main
    itaqui_r = rail.nearest(PORTO_ITAQUI, main_rail)
    term = {}
    for t in TERMINAIS:
        rn = rail.nearest(t["ref"], main_rail)
        t["xy"] = rail.xy[rn]
        t["rail_node"] = rn
        t["road_node"] = road.nearest(t["xy"], main_road)
        t["acesso_km"] = hav(t["xy"], road.xy[t["road_node"]])
        term[t["id"]] = t
    rail_dist = {}
    for t in TERMINAIS:
        d, prev = rail.dijkstra(t["rail_node"], lambda l: l["ext"])
        pth = Graph.path(prev, t["rail_node"], itaqui_r)
        rail_dist[t["id"]] = (d.get(itaqui_r), pth)
        print("ferro", t["id"], "→ Itaqui km", round(d.get(itaqui_r, -1)), "acesso rodo km", round(t["acesso_km"], 1))

    dest_nodes = {
        "BAR": road.nearest(BARCARENA, main_road),
        "MIR": road.nearest(MIRITITUBA, main_road),
        "ROO": road.nearest(RONDONOPOLIS, main_road),
    }
    for k, n in dest_nodes.items():
        print("destino", k, road.xy[n])
    hidro_km = hav(MIRITITUBA, BARCARENA) * P.CIRC_HIDRO
    ferro_sul_km = hav(RONDONOPOLIS, SANTOS) * P.CIRC_FERRO_SUL

    # ------------------------------------------------------------ zonas (municípios)
    cent = {}
    for uf in (51, 15, 17):
        for f in load(f"ibge_malha_{uf}.json")["features"]:
            gg = shape(f["geometry"])
            c = gg.representative_point()
            cent[f["properties"]["codarea"]] = (c.x, c.y)
    zonas = collections.defaultdict(dict)
    meta = {}
    for r in csv.DictReader(open(os.path.join(PROC, "producao_municipal.csv"), encoding="utf-8")):
        if r["produto"] in P.EXCEDENTE:
            zonas[r["cod_ibge"]][r["produto"]] = float(r["producao"]) * P.EXCEDENTE[r["produto"]]
            meta[r["cod_ibge"]] = (r["municipio"], r["uf"], r["subregiao"])

    # ------------------------------------------------------------ alternativas por cenário
    ALTS = [
        ("ROD_BARCARENA", "Rodoviário direto → Barcarena/Vila do Conde (PA)", "Rodoviário", "Barcarena/PA", 0),
        ("ROD_HID_MIRITITUBA", "Rodo → Miritituba (ETC) + hidrovia Tapajós/Amazonas → Barcarena", "Rodo-hidroviário", "Barcarena/PA", 0),
        ("FER_PALMEIRANTE", "Rodo → TIPA Palmeirante + FNS/EFC → Itaqui", "Rodoferroviário", "Itaqui/MA", 0),
        ("FER_PORTO_NACIONAL", "Rodo → TIPN Porto Nacional + FNS/EFC → Itaqui", "Rodoferroviário", "Itaqui/MA", 0),
        ("FER_RONDONOPOLIS", "Rodo → Rondonópolis + ferrovia (Rumo) → Santos", "Rodoferroviário", "Santos/SP", 0),
        ("FER_MARABA", "Rodo → Marabá + EFC → Itaqui (POTENCIAL)", "Rodoferroviário", "Itaqui/MA", 3),
    ]
    CEN = {0: "C0 — Situação atual", 1: "C1 — BR-158/MT pavimentada + contorno TI",
           2: "C2 — C1 + PA-287/travessia Araguaia/TO-335 + FNS", 3: "C3 — C2 + redistribuição multimodal"}

    od_rows, loads = [], collections.defaultdict(lambda: collections.defaultdict(float))
    dirs = collections.defaultdict(lambda: collections.defaultdict(float))
    rail_loads = collections.defaultdict(lambda: collections.defaultdict(float))
    br158_use = collections.defaultdict(float)
    by_prod = collections.defaultdict(lambda: collections.defaultdict(float))   # lid -> (s, prod) -> t
    link_orig = collections.defaultdict(lambda: collections.defaultdict(float))  # lid -> (s, origem) -> t
    link_dest = collections.defaultdict(lambda: collections.defaultdict(float))  # lid -> (s, destino) -> t
    eixo = {}
    for s in CEN:
        cf = lambda l, s=s: road_cost(l, s)
        # árvores de caminho mínimo a partir de cada destino/terminal (rede não-direcionada)
        trees = {}
        for key, node in list(dest_nodes.items()) + [(t["id"], t["road_node"]) for t in TERMINAIS]:
            trees[key] = (node, *road.dijkstra(node, cf))
        for cod, prods in zonas.items():
            if cod not in cent:
                continue
            zn = road.nearest(cent[cod], main_road)
            con_km = hav(cent[cod], road.xy[zn])
            alts = []
            for aid, adesc, modal, destino, smin in ALTS:
                if s < smin:
                    continue
                if aid == "ROD_BARCARENA":
                    tk, extra_km, extra_c, extra_h, mk = "BAR", 0, 0, 0, {}
                elif aid == "ROD_HID_MIRITITUBA":
                    tk = "MIR"; extra_km = hidro_km
                    extra_c = P.CUSTO_TRANSBORDO + hidro_km * P.CUSTO_HIDRO
                    extra_h = P.TEMPO_TRANSBORDO_H + hidro_km / P.VEL_HIDRO; mk = {"hidro": hidro_km}
                elif aid == "FER_RONDONOPOLIS":
                    tk = "ROO"; extra_km = ferro_sul_km
                    extra_c = P.CUSTO_TRANSBORDO + ferro_sul_km * P.CUSTO_FERRO * (1 - (P.C3_DESCONTO_FERRO if s == 3 else 0))
                    extra_h = P.TEMPO_TRANSBORDO_H + ferro_sul_km / P.VEL_FERRO; mk = {"ferro": ferro_sul_km}
                else:
                    tk = {"FER_PALMEIRANTE": "TIPA", "FER_PORTO_NACIONAL": "TIPN", "FER_MARABA": "MAB"}[aid]
                    fk = rail_dist[tk][0]
                    tb = P.CUSTO_TRANSBORDO * (1 - (P.C3_DESCONTO_TRANSBORDO if s == 3 else 0))
                    extra_km = fk
                    extra_c = tb + fk * P.CUSTO_FERRO * (1 - (P.C3_DESCONTO_FERRO if s == 3 else 0)) + term[tk]["acesso_km"] * P.CUSTO_ROD_PAV
                    extra_h = P.TEMPO_TRANSBORDO_H + fk / P.VEL_FERRO; mk = {"ferro": fk}
                src, dist, prev = trees[tk]
                if zn not in dist:
                    continue
                pth = Graph.path(prev, src, zn)  # destino → zona; inverter para sentido do fluxo
                road_km = sum(road.links[l]["ext"] for l, _ in pth) + con_km
                road_h = sum(road_time(road.links[l]) for l, _ in pth) + con_km / P.VEL_CONECTOR
                c = dist[zn] + con_km * P.CUSTO_ROD_PAV + extra_c
                alts.append(dict(aid=aid, desc=adesc, modal=modal, destino=destino, custo=c, road_km=road_km,
                                 outro_km=extra_km, h=road_h + extra_h, path=pth, mk=mk))
            if not alts:
                continue
            cmin = min(a["custo"] for a in alts)
            den = sum(math.exp(-P.THETA * (a["custo"] - cmin)) for a in alts)
            for a in alts:
                a["share"] = math.exp(-P.THETA * (a["custo"] - cmin)) / den
            nome, uf, sr = meta[cod]
            for prod, tons in prods.items():
                for a in alts:
                    t = tons * a["share"]
                    usa158 = any(road.links[l]["cod"] == "158" for l, _ in a["path"])
                    km158 = sum(road.links[l]["ext"] for l, _ in a["path"] if road.links[l]["cod"] == "158")
                    if usa158:
                        br158_use[(s, prod)] += t
                    od_rows.append(dict(cenario=CEN[s], cen=s, cod_origem=cod, origem=f"{nome}/{uf}", subregiao=sr,
                                        destino=a["destino"], alternativa=a["desc"], produto=prod,
                                        toneladas=round(t), participacao_pct=round(100 * a["share"], 1),
                                        modal_atual_ou_potencial=a["modal"], dist_rod_km=round(a["road_km"]),
                                        dist_outro_modo_km=round(a["outro_km"]), dist_total_km=round(a["road_km"] + a["outro_km"]),
                                        km_na_br158=round(km158), tempo_h=round(a["h"], 1), custo_r_t=round(a["custo"], 1),
                                        caminhoes_ano=round(t * (a["road_km"] > 0) / P.PAYLOAD_T),
                                        usa_br158="sim" if usa158 else "não",
                                        classificacao="ESTIMATIVA (modelo; parâmetros HIPÓTESE)" if s == 0 else "CENÁRIO"))
                    for lid, fwd in a["path"]:
                        loads[lid][s] += t
                        by_prod[lid][(s, prod)] += t
                        link_orig[lid][(s, f"{nome}/{uf}")] += t
                        link_dest[lid][(s, a["destino"] + " via " + a["modal"].lower())] += t
                        # caminho foi calculado a partir do destino: fwd=True significa destino→zona ao longo da geometria;
                        # o fluxo real (zona→destino) é o oposto.
                        dirs[lid][s] += (-t if fwd else t)
                    if a["aid"].startswith("FER_") and a["aid"] != "FER_RONDONOPOLIS":
                        tk = {"FER_PALMEIRANTE": "TIPA", "FER_PORTO_NACIONAL": "TIPN", "FER_MARABA": "MAB"}[a["aid"]]
                        for lid, fwd in rail_dist[tk][1] or []:
                            rail_loads[lid][s] += t
                            by_prod[lid][(s, prod)] += t
                            link_orig[lid][(s, f"{nome}/{uf}")] += t
                            link_dest[lid][(s, a["destino"])] += t
                            dirs[lid][s] += (t if fwd else -t)
        # eixo principal Ribeirão Cascalheira → TIPA
        zn = road.nearest(cent["5107180"], main_road)
        src, dist, prev = trees["TIPA"]
        pth = Graph.path(prev, src, zn)
        if pth:
            seg = collections.OrderedDict()
            for lid, _ in reversed(pth):
                l = road.links[lid]
                k = f"{l['cod']}/{l['uf']}" if l["cod"] not in ("-",) else "Conector/urbano"
                if l["tipo"] == "Travessia":
                    k = "Travessia (balsa) " + k
                seg[k] = seg.get(k, 0) + l["ext"]
            eixo[s] = dict(total=sum(seg.values()), seg=seg, custo=dist.get(zn))
            print(CEN[s], "eixo R.Cascalheira→TIPA km", round(eixo[s]["total"]), {k: round(v) for k, v in seg.items()})

    # ------------------------------------------------------------ saídas tabulares
    with open(os.path.join(PROC, "matriz_od.csv"), "w", newline="", encoding="utf-8") as f:
        cols = ["cenario", "cod_origem", "origem", "subregiao", "destino", "alternativa", "produto", "toneladas",
                "participacao_pct", "modal_atual_ou_potencial", "dist_rod_km", "dist_outro_modo_km", "dist_total_km",
                "km_na_br158", "tempo_h", "custo_r_t", "caminhoes_ano", "usa_br158", "classificacao"]
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        for r in od_rows:
            if r["toneladas"] >= 1:
                w.writerow(r)

    # indicadores por cenário
    ind = collections.defaultdict(dict)
    for s in CEN:
        rows = [r for r in od_rows if r["cen"] == s]
        tot = sum(r["toneladas"] for r in rows)
        ferro = sum(r["toneladas"] for r in rows if r["modal_atual_ou_potencial"] == "Rodoferroviário")
        hid = sum(r["toneladas"] for r in rows if r["modal_atual_ou_potencial"] == "Rodo-hidroviário")
        ind[s].update({
            "Carga modelada (t/ano)": tot,
            "Participação rodoferroviária (%)": 100 * ferro / tot,
            "Participação rodo-hidroviária (%)": 100 * hid / tot,
            "Participação rodoviária pura (%)": 100 * (tot - ferro - hid) / tot,
            "Carga via TIPA Palmeirante (t/ano)": sum(r["toneladas"] for r in rows if "Palmeirante" in r["alternativa"]),
            "Carga destinada a Itaqui (t/ano)": sum(r["toneladas"] for r in rows if r["destino"] == "Itaqui/MA"),
            "Carga que usa a BR-158 (t/ano)": sum(r["toneladas"] for r in rows if r["usa_br158"] == "sim"),
            "Custo médio ponderado (R$/t)": sum(r["toneladas"] * r["custo_r_t"] for r in rows) / tot,
            "Distância rodoviária média ponderada (km)": sum(r["toneladas"] * r["dist_rod_km"] for r in rows) / tot,
            "Tempo médio ponderado (h)": sum(r["toneladas"] * r["tempo_h"] for r in rows) / tot,
            "t·km rodoviárias (bilhões)": sum(r["toneladas"] * r["dist_rod_km"] for r in rows) / 1e9,
            "Viagens de caminhão/ano (carregadas)": sum(r["caminhoes_ano"] for r in rows),
            "Eixo R. Cascalheira→Palmeirante (km rodoviários)": eixo.get(s, {}).get("total", float("nan")),
        })
    with open(os.path.join(PROC, "indicadores_cenarios.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["indicador"] + [CEN[s] for s in CEN] + ["classificacao"])
        for k in ind[0]:
            w.writerow([k] + [round(ind[s][k], 1) for s in CEN] + ["ESTIMATIVA (C0) / CENÁRIO (C1–C3); parâmetros HIPÓTESE"])
    with open(os.path.join(PROC, "intervencoes_cenarios.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["cenario_inicio", "intervencao", "extensao_km", "classificacao"])
        for r in ilog:
            w.writerow([r[0], r[1], round(r[2], 2), r[3]])
    with open(os.path.join(PROC, "eixo_principal_segmentos.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["cenario", "segmento", "extensao_km", "fonte", "classificacao"])
        for s, e in eixo.items():
            for k, v in e["seg"].items():
                w.writerow([CEN[s], k, round(v, 1), "Caminho mínimo na rede de simulação (geometria PNCT 2023)", "ESTIMATIVA (medição em rede)"])
    with open(os.path.join(PROC, "parametros_modelo.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["parametro", "valor", "unidade", "descricao", "classificacao"])
        for r in P.PARAM_DOC:
            w.writerow(list(r) + ["HIPÓTESE (não calibrado)"])

    # ------------------------------------------------------------ criticidade (links com carga)
    ti_tree = STRtree(TI_GEOMS)
    uc_valid = [(g, UC_FEATS[i]["properties"]["Nome"]) for i, g in enumerate(UC_GEOMS) if g is not None]
    uc_tree = STRtree([g for g, _ in uc_valid])
    maxload = max((max(v.values()) for v in loads.values()), default=1)
    vmax = max((l["vmda"] or 0) for l in road.links.values() if l["cod"] in ("158", "287", "335", "155", "153"))
    crit_rows, road_feats = [], []
    for lid, l in road.links.items():
        ls = LineString(l["coords"])
        ld = loads.get(lid, {})
        is_axis = l["cod"] in ("158", "155", "287", "335", "PA-287/TO-335", "242", "153", "010", "163", "070", "230", "222", "364", "150")
        if not ld and not is_axis:
            continue
        ti_hit = [TI_NAMES[i] for i in ti_tree.query(ls) if TI_GEOMS[i].intersects(ls)]
        ti_near = [TI_NAMES[i] for i in ti_tree.query(ls.buffer(0.09)) if TI_GEOMS[i].distance(ls) < 0.09] if not ti_hit else []
        uc_hit = [uc_valid[i][1] for i in uc_tree.query(ls) if uc_valid[i][0].intersects(ls)]
        comps = {
            "pavimento": 0 if l["pav"] else 1,
            "travessia": 1 if l["tipo"] == "Travessia" else 0,
            "carga_c0": (ld.get(0, 0) / maxload) if maxload else 0,
            "vmda": (l["vmda"] / vmax) if l["vmda"] else None,
            "interf_ti": 1 if ti_hit else (0.5 if ti_near else 0),
            "interf_uc": 1 if uc_hit else 0,
            "velocidade": max(0, 1 - l["vel"] / 80),
        }
        vals = [v for v in comps.values() if v is not None]
        idx = sum(vals) / len(vals)
        props = dict(id=lid, rodovia=l["cod"], uf=l["uf"], tipo=l["tipo"], extensao_km=round(l["ext"], 2),
                     pavimentada=l["pav"], velocidade_kmh=l["vel"], vmda_dnit=l["vmda"],
                     vmda_crescente=l.get("vmda_cresc"), vmda_decrescente=l.get("vmda_decr"),
                     codigo_snv=l.get("snv"), obra_snv=l.get("obra_snv"), classif_superficie=l["classif"],
                     cenario_min=l.get("cenario_min", 0), cenario_max=l.get("cenario_max", 99),
                     ti_intersecta=";".join(ti_hit), ti_ate_10km=";".join(ti_near), uc_intersecta=";".join(uc_hit),
                     criticidade=round(idx, 3), fonte=l["fonte"])
        for s in CEN:
            props[f"carga_c{s}_t"] = round(ld.get(s, 0))
            props[f"sentido_c{s}"] = 1 if dirs[lid][s] >= 0 else -1
            props[f"caminhoes_dia_pico_c{s}"] = round(ld.get(s, 0) * P.FRACAO_PICO / P.DIAS_PICO / P.PAYLOAD_T, 1)
        for k, v in comps.items():
            props[f"crit_{k}"] = None if v is None else round(v, 3)
        if ld:
            crit_rows.append(props)
        road_feats.append(dict(type="Feature", properties=props,
                               geometry=mapping(ls.simplify(0.003, preserve_topology=False))))
    # Etapa 4 — comparação tráfego DNIT (PNCT 2023) × caminhões estimados pelo modelo
    with open(os.path.join(PROC, "br158_trafego_vs_carga.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["link", "codigo_snv", "rodovia", "uf", "extensao_km", "pavimentada_snv", "vmda_total_dnit_pnct2023", "vmda_crescente",
                    "vmda_decrescente", "carga_graos_c0_t_ano", "caminhoes_carregados_dia_medio_c0",
                    "caminhoes_carregados_dia_pico_c0", "caminhoes_dia_pico_ida_e_volta_c0", "razao_pico_ida_volta_sobre_vmda",
                    "classificacao_vmda", "classificacao_caminhoes"])
        for lid, l in road.links.items():
            if l["cod"] != "158" or lid.endswith("_C1") or lid.startswith("C1_"):
                continue
            t = loads.get(lid, {}).get(0, 0)
            med = t / 365 / P.PAYLOAD_T
            pico = t * P.FRACAO_PICO / P.DIAS_PICO / P.PAYLOAD_T
            w.writerow([lid, l.get("snv") or "", "BR-158", l["uf"], round(l["ext"], 1), l["pav"], l["vmda"], l.get("vmda_cresc"), l.get("vmda_decr"),
                        round(t), round(med, 1), round(pico, 1), round(2 * pico, 1),
                        round(2 * pico / l["vmda"], 2) if l["vmda"] else "",
                        "DADO OFICIAL (DNIT — PNCT 2023)" if l["vmda"] else "SEM DADO NA FONTE",
                        "ESTIMATIVA (modelo; parâmetros HIPÓTESE)"])

    with open(os.path.join(PROC, "criticidade_links.csv"), "w", newline="", encoding="utf-8") as f:
        cols = list(crit_rows[0].keys())
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        for r in sorted(crit_rows, key=lambda r: -r["criticidade"]):
            w.writerow(r)

    def dump(name, feats):
        def rnd(o):
            if isinstance(o, float):
                return round(o, 4)
            if isinstance(o, (list, tuple)):
                return [rnd(x) for x in o]
            if isinstance(o, dict):
                return {k: rnd(v) for k, v in o.items()}
            return o
        with open(os.path.join(GEO, name), "w", encoding="utf-8") as f:
            json.dump({"type": "FeatureCollection", "features": rnd(feats)}, f, ensure_ascii=False, separators=(",", ":"))

    def enrich(props, lid):
        for sc in CEN:
            props[f"soja_c{sc}_t"] = round(by_prod[lid].get((sc, "Soja (em grão)"), 0))
            props[f"milho_c{sc}_t"] = round(by_prod[lid].get((sc, "Milho (em grão)"), 0))
        for sc in CEN:
            o = sorted(((k[1], v) for k, v in link_orig[lid].items() if k[0] == sc), key=lambda x: -x[1])[:6]
            d = sorted(((k[1], v) for k, v in link_dest[lid].items() if k[0] == sc), key=lambda x: -x[1])[:4]
            props[f"origens_c{sc}"] = "; ".join(f"{n} (" + f"{v/1e3:,.0f}".replace(",", ".") + " mil t)" for n, v in o)
            props[f"destinos_c{sc}"] = "; ".join(f"{n} (" + f"{v/1e3:,.0f}".replace(",", ".") + " mil t)" for n, v in d)

    for fe in road_feats:
        enrich(fe["properties"], fe["properties"]["id"])
    dump("rede_rodoviaria.geojson", road_feats)

    rail_feats = []
    for lid, l in rail.links.items():
        props = dict(id=lid, ferrovia=l["cod"], linha=l["linha"], operador=l["operador"], uf=l["uf"], bitola=l["bitola"],
                     extensao_km=round(l["ext"], 1), fonte=l["fonte"])
        for s in CEN:
            props[f"carga_c{s}_t"] = round(rail_loads.get(lid, {}).get(s, 0))
            props[f"sentido_c{s}"] = 1 if dirs[lid][s] >= 0 else -1
        enrich(props, lid)
        rail_feats.append(dict(type="Feature", properties=props,
                               geometry=mapping(LineString(l["coords"]).simplify(0.003))))
    dump("rede_ferroviaria.geojson", rail_feats)

    # terminais, portos e destinos
    pts = []
    for t in TERMINAIS:
        pts.append(dict(type="Feature", geometry=mapping(Point(t["xy"])),
                        properties=dict(id=t["id"], nome=t["nome"], municipio=t["mun"], tipo=t["tipo"], operador=t["operador"],
                                        precisao=t["precisao"], dados=t["dado"],
                                        dist_ferro_itaqui_km=round(rail_dist[t["id"]][0] or 0),
                                        carga_modelada_c0_t=round(sum(r["toneladas"] for r in od_rows if r["cen"] == 0 and t["mun"].split("/")[0] in r["alternativa"])),
                                        carga_modelada_c2_t=round(sum(r["toneladas"] for r in od_rows if r["cen"] == 2 and t["mun"].split("/")[0] in r["alternativa"])),
                                        carga_modelada_c3_t=round(sum(r["toneladas"] for r in od_rows if r["cen"] == 3 and t["mun"].split("/")[0] in r["alternativa"])))))
    for pid, nome, xy, tipo, prec in [
        ("ITQ", "Porto do Itaqui (São Luís/MA)", PORTO_ITAQUI, "Porto organizado", "ANTAQ"),
        ("BAR", "Barcarena / Vila do Conde (PA)", BARCARENA, "Porto organizado", "aproximada"),
        ("MIR", "Miritituba — Estações de Transbordo (Itaituba/PA)", MIRITITUBA, "ETC hidroviária", "ANTAQ"),
        ("STM", "Porto de Santarém (PA)", SANTAREM, "Porto organizado", "ANTAQ"),
        ("ROO", "Rondonópolis (MT) — terminal ferroviário Rumo", RONDONOPOLIS, "Terminal rodoferroviário", "aproximada"),
    ]:
        pts.append(dict(type="Feature", geometry=mapping(Point(xy)),
                        properties=dict(id=pid, nome=nome, tipo=tipo, precisao=prec)))
    dump("terminais_portos.geojson", pts)

    # zonas (centróides) com produção e linhas de desejo C0/C2
    zfe, dl = [], []
    dest_xy = {"Itaqui/MA": PORTO_ITAQUI, "Barcarena/PA": BARCARENA, "Santos/SP": RONDONOPOLIS}
    for cod, prods in zonas.items():
        if cod not in cent:
            continue
        nome, uf, sr = meta[cod]
        zfe.append(dict(type="Feature", geometry=mapping(Point(cent[cod])),
                        properties=dict(cod_ibge=cod, municipio=nome, uf=uf, subregiao=sr,
                                        soja_excedente_t=round(prods.get("Soja (em grão)", 0)),
                                        milho_excedente_t=round(prods.get("Milho (em grão)", 0)))))
    agg = collections.defaultdict(float)
    for r in od_rows:
        agg[(r["cen"], r["cod_origem"], r["destino"], r["produto"], r["modal_atual_ou_potencial"])] += r["toneladas"]
    for (s, cod, dest, prod, modal), t in agg.items():
        if t < 5000:
            continue
        dl.append(dict(type="Feature", geometry=mapping(LineString([cent[cod], dest_xy[dest]])),
                       properties=dict(cenario=s, origem=meta[cod][0] + "/" + meta[cod][1], destino=dest, produto=prod,
                                       modal=modal, toneladas=round(t))))
    dump("zonas_producao.geojson", zfe)
    dump("linhas_desejo_od.geojson", dl)

    # municípios (polígonos) com produção — para coropléticos
    prod_by = collections.defaultdict(dict)
    for r in csv.DictReader(open(os.path.join(PROC, "producao_municipal.csv"), encoding="utf-8")):
        prod_by[r["cod_ibge"]][r["produto"]] = int(r["producao"])
    serie = collections.defaultdict(dict)
    for r in csv.DictReader(open(os.path.join(PROC, "producao_serie_soja_milho.csv"), encoding="utf-8")):
        tag = "soja" if r["produto"].startswith("Soja") else "milho"
        for k, v in r.items():
            if k.isdigit():
                serie[r["cod_ibge"]][f"{tag}_{k}"] = int(v) if v else 0
    mfe = []
    for uf in (51, 15, 17):
        for f in load(f"ibge_malha_{uf}.json")["features"]:
            cod = f["properties"]["codarea"]
            if cod not in prod_by:
                continue
            gg = shape(f["geometry"]).simplify(0.01)
            p = prod_by[cod]
            mfe.append(dict(type="Feature", geometry=mapping(gg), properties=dict(
                cod_ibge=cod, municipio=meta.get(cod, ("", "", ""))[0], uf=meta.get(cod, ("", "", ""))[1],
                soja_t=p.get("Soja (em grão)", 0), milho_t=p.get("Milho (em grão)", 0),
                algodao_t=p.get("Algodão herbáceo (em caroço)", 0), bovinos_cab=p.get("Bovino (efetivo do rebanho)", 0),
                subregiao=meta.get(cod, ("", "", ""))[2], **serie.get(cod, {}))))
    dump("municipios_area_estudo.geojson", mfe)

    # restrições: TIs, UCs, contorno
    tfe = []
    for f, gg in zip(TI_FEATS, TI_GEOMS):
        p = f["properties"]
        tfe.append(dict(type="Feature", geometry=mapping(gg.simplify(0.005)), properties=dict(
            nome=p["terrai_nome"], etnia=p["etnia_nome"], municipios=p["municipio_nome"], uf=p["uf_sigla"],
            area_ha=p["superficie_perimetro_ha"], fase=p["fase_ti"], modalidade=p["modalidade_ti"],
            fonte="FUNAI — GeoServer tis_poligonais (consulta 2026-09-30)")))
    dump("terras_indigenas.geojson", tfe)
    ufe = []
    for f, gg in zip(UC_FEATS, UC_GEOMS):
        if gg is None:
            continue
        p = f["properties"]
        ufe.append(dict(type="Feature", geometry=mapping(gg.simplify(0.005)), properties=dict(
            nome=p["Nome"], categoria=p["Categoria"], grupo=p["Grupo"], jurisdicao=p["Jurisdicao"],
            ano_criacao=p["Ano_Criacao"], fonte="ICMBio via DNIT GeoServer (vw_icmbio_unid_conserv)")))
    dump("unidades_conservacao.geojson", ufe)


    json.dump({"cenarios": CEN, "indicadores": {str(s): ind[s] for s in CEN},
               "eixo": {str(s): {"total": e["total"], "seg": e["seg"]} for s, e in eixo.items()},
               "br158_uso": {f"{s}|{p}": v for (s, p), v in br158_use.items()},
               "hidro_km": hidro_km, "ferro_sul_km": ferro_sul_km,
               "rail_itaqui_km": {k: v[0] for k, v in rail_dist.items()},
               "acesso_terminal_km": {t["id"]: t["acesso_km"] for t in TERMINAIS}},
              open(os.path.join(PROC, "resumo_modelo.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for s in CEN:
        print(CEN[s], {k: round(v, 1) for k, v in ind[s].items()})


if __name__ == "__main__":
    main()
