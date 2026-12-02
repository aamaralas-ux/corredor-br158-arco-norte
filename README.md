# Corredor BR-158/MT · Redenção · PA-287/TO-335 · Palmeirante · FNS

Estudo técnico-geoespacial do corredor logístico e protótipo de WebGIS.

> **Análise independente**, feita a partir de dados públicos (IBGE, MDIC/Comex Stat, DNIT, ANTT, CONAB, FUNAI, ICMBio e PNL 2050). Não representa posição oficial de nenhum órgão público. Os parâmetros do modelo são hipóteses não calibradas.

- **Relatório executivo e diagnóstico:** [`docs/relatorio.md`](docs/relatorio.md)
- **Especificação do WebGIS:** [`docs/especificacao_webgis.md`](docs/especificacao_webgis.md)
- **Mapas estáticos (SVG):** [`docs/mapas/`](docs/mapas): rede, fluxos C0/C2/C3, restrições
- **Base de dados e matriz O/D:** [`data/processed/`](data/processed), [`data/geo/`](data/geo)
- **Linha documental 2024–2026:** [`docs/linha_documental.md`](docs/linha_documental.md)
- **Dicionário e fontes:** [`docs/dicionario_dados.md`](docs/dicionario_dados.md), [`docs/fontes.csv`](docs/fontes.csv)

## Reproduzir
```bash
python3 scripts/00_fetch_snv.py            # geometria SNV 202301B (DNIT) — versão anterior, para comparação
python3 scripts/00b_snv_202607A.py         # malha SNV 202607A (shapefile em data/202607A; requer pyshp) + comparação
python3 scripts/00c_limites_rotulos.py      # limites das UFs e rótulos/busca de municípios (IBGE) → webgis/data
python3 scripts/01_process_ibge.py
python3 scripts/01b_process_comex.py
python3 scripts/02a_trafego_snv.py         # malha SNV 202607A + VMDa DNIT (PNCT 2023)
python3 scripts/02_build_model.py
python3 scripts/02b_ferrovia_observada.py  # fluxo ferroviário observado ANTT/SIADE
python3 scripts/02c_pnl2050.py             # empreendimentos do PNL 2050 sobre os trechos (rótulos nº-PNL)
python3 scripts/04_od_viz.py               # dados da visualização O/D (arcos + Sankey)
python3 scripts/03_static_maps.py
cp data/geo/*.geojson data/processed/resumo_modelo.json webgis/data/
python3 -m http.server 8158 --directory webgis
```
Requer Python 3 + `shapely` + `openpyxl`. Os parâmetros do modelo ficam em `scripts/params.py` e são **hipóteses não calibradas**.

## Dados não versionados

- `data/raw/EXP_2025.csv` (108 MB, acima do limite do GitHub): base de exportações por NCM do MDIC/Comex Stat, usada em `scripts/01b_process_comex.py`. Baixe em <https://balanca.economia.gov.br/balanca/bd/comexstat-bd/ncm/EXP_2025.csv> e salve em `data/raw/`.

## Referências

Documentos de terceiros (PDFs, relatórios e páginas de notícia) não são redistribuídos neste repositório. Os links para cada um estão em [`docs/linha_documental.md`](docs/linha_documental.md) e [`docs/fontes.csv`](docs/fontes.csv). As séries de dados abertos da ANTT usadas no estudo ficam em `docs/referencias/`.
