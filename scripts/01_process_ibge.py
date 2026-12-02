"""Etapa 2 — Produção de cargas (IBGE/SIDRA).

Entrada: data/raw/sidra_*.json (API SIDRA, baixados em 2026-09-30)
Saída:   data/processed/producao_municipal.csv
         data/processed/producao_serie_soja_milho.csv
         data/processed/rebanho_bovino.csv
         data/processed/producao_uf.csv

Classificação de todos os valores: DADO OFICIAL (IBGE).
"""
import csv, json, os, collections

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, "data", "raw")
OUT = os.path.join(ROOT, "data", "processed")
os.makedirs(OUT, exist_ok=True)

# Sub-regiões funcionais do corredor. É um agrupamento analítico (HIPÓTESE de
# trabalho), não uma divisão oficial. Define os destinos *candidatos* de cada
# município — a rota efetivamente usada NÃO é assumida aqui: ela é estimada no
# modelo de escolha (scripts/03_build_model.py).
SUBREGIAO = {
    # MT — Norte Araguaia (ao norte da TI Marãiwatsédé; eixo BR-158 → PA)
    "Porto Alegre do Norte": "MT-Norte Araguaia", "Confresa": "MT-Norte Araguaia",
    "Vila Rica": "MT-Norte Araguaia", "Santa Terezinha": "MT-Norte Araguaia",
    "Canabrava do Norte": "MT-Norte Araguaia", "São José do Xingu": "MT-Norte Araguaia",
    "Santa Cruz do Xingu": "MT-Norte Araguaia", "Luciara": "MT-Norte Araguaia",
    "Novo Santo Antônio": "MT-Norte Araguaia", "Serra Nova Dourada": "MT-Norte Araguaia",
    # MT — Médio Araguaia (trecho do contorno / Ribeirão Cascalheira)
    "Ribeirão Cascalheira": "MT-Médio Araguaia", "Bom Jesus do Araguaia": "MT-Médio Araguaia",
    "Alto Boa Vista": "MT-Médio Araguaia", "São Félix do Araguaia": "MT-Médio Araguaia",
    # MT — Vale do Araguaia sul (Canarana/Querência/Água Boa)
    "Querência": "MT-Araguaia Sul", "Canarana": "MT-Araguaia Sul", "Água Boa": "MT-Araguaia Sul",
    "Nova Xavantina": "MT-Araguaia Sul", "Cocalinho": "MT-Araguaia Sul",
    "Novo São Joaquim": "MT-Araguaia Sul", "Nova Nazaré": "MT-Araguaia Sul",
    # PA — Sul do Pará (Araguaia paraense)
    "Santana do Araguaia": "PA-Sul", "Santa Maria das Barreiras": "PA-Sul", "Redenção": "PA-Sul",
    "Conceição do Araguaia": "PA-Sul", "Floresta do Araguaia": "PA-Sul", "Cumaru do Norte": "PA-Sul",
    "Pau D'Arco": "PA-Sul", "Rio Maria": "PA-Sul", "Xinguara": "PA-Sul", "Sapucaia": "PA-Sul",
}
DESTINOS_CANDIDATOS = {
    "MT-Norte Araguaia": "Itaqui/MA (via BR-158/PA + PA-287/TO-335 + FNS, ou via Marabá/EFC); Barcarena/PA (rodoviário); Miritituba/PA (BR-163)",
    "MT-Médio Araguaia": "Itaqui/MA (norte, via FNS) ou terminais ferroviários ao sul (Rondonópolis/MT; FNS-Rumo em GO) → Santos",
    "MT-Araguaia Sul": "Terminais ferroviários ao sul (Rondonópolis/MT; Rio Verde/São Simão-GO) → Santos; FNS-norte como alternativa",
    "PA-Sul": "Itaqui/MA (via PA-287/TO-335 + FNS ou via Marabá/EFC); Barcarena/PA (rodoviário)",
    "TO": "Terminais da FNS (Palmeirante, Porto Nacional, Colinas/Guaraí) → Itaqui/MA",
}


def sidra(path):
    rows = json.load(open(os.path.join(RAW, path), encoding="utf-8"))
    return rows[1:]  # primeira linha = cabeçalho descritivo


def num(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None  # "-", "...", "X" (sigilo) etc.


def split_nome(n):
    nome, uf = n.rsplit(" (", 1)
    return nome, uf.rstrip(")")


def subregiao(nome, uf):
    if uf == "TO":
        return "TO"
    return SUBREGIAO.get(nome, f"{uf}-outros")


def main():
    area = {(r["D1C"], r["D4N"]): num(r["V"]) for r in sidra("sidra_1612_area.json")}

    with open(os.path.join(OUT, "producao_municipal.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["cod_ibge", "municipio", "uf", "subregiao", "produto", "producao", "unidade",
                    "area_colhida_ha", "ano", "destino_potencial", "classificacao_destino",
                    "fonte", "classificacao"])
        for r in sidra("sidra_1612_pam.json"):
            v = num(r["V"])
            if not v:
                continue
            nome, uf = split_nome(r["D1N"])
            sr = subregiao(nome, uf)
            w.writerow([r["D1C"], nome, uf, sr, r["D4N"], int(v), r["MN"],
                        area.get((r["D1C"], r["D4N"])) or "", r["D3N"],
                        DESTINOS_CANDIDATOS.get(sr, ""), "HIPÓTESE (destinos candidatos)",
                        "IBGE/PAM tabela 1612 (SIDRA), variável 214", "DADO OFICIAL"])

        for r in sidra("sidra_3939_bovinos.json"):
            v = num(r["V"])
            if not v:
                continue
            nome, uf = split_nome(r["D1N"])
            sr = subregiao(nome, uf)
            w.writerow([r["D1C"], nome, uf, sr, "Bovino (efetivo do rebanho)", int(v), "Cabeças", "",
                        r["D3N"], "Frigoríficos regionais (carne) / mercado de reposição (gado vivo)",
                        "HIPÓTESE (destinos candidatos)", "IBGE/PPM tabela 3939 (SIDRA)", "DADO OFICIAL"])

    serie = collections.defaultdict(dict)
    for r in sidra("sidra_1612_serie.json"):
        serie[(r["D1C"], r["D1N"], r["D4N"])][r["D3N"]] = num(r["V"])
    anos = sorted({a for d in serie.values() for a in d})
    with open(os.path.join(OUT, "producao_serie_soja_milho.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["cod_ibge", "municipio", "uf", "produto"] + anos + ["fonte", "classificacao"])
        for (cod, n, prod), d in sorted(serie.items()):
            nome, uf = split_nome(n)
            w.writerow([cod, nome, uf, prod] + [("" if d.get(a) is None else int(d[a])) for a in anos]
                       + ["IBGE/PAM 1612", "DADO OFICIAL"])

    with open(os.path.join(OUT, "producao_uf.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["territorio", "produto", "producao_t", "ano", "fonte", "classificacao"])
        for r in sidra("sidra_1612_uf.json"):
            w.writerow([r["D1N"], r["D4N"], int(num(r["V"]) or 0), r["D3N"], "IBGE/PAM 1612", "DADO OFICIAL"])

    # Resumo por sub-região (para o relatório)
    tot = collections.defaultdict(lambda: collections.defaultdict(float))
    with open(os.path.join(OUT, "producao_municipal.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            tot[r["subregiao"]][r["produto"]] += float(r["producao"])
    with open(os.path.join(OUT, "producao_subregiao.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["subregiao", "produto", "producao", "fonte", "classificacao"])
        for sr in sorted(tot):
            for p, v in sorted(tot[sr].items(), key=lambda x: -x[1]):
                w.writerow([sr, p, int(v), "IBGE/PAM 1612 e PPM 3939 (soma municipal)", "DADO OFICIAL (agregado)"])
    print("ok: producao_*")


if __name__ == "__main__":
    main()
