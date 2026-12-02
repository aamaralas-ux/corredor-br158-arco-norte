# Scripts de processamento

Ordem de execução (Python 3 + shapely + openpyxl; `00b` também requer `pyshp`):

0. `00_fetch_snv.py` — geometria SNV 202301B (DNIT) para MT, PA, TO, MA e GO.
0b. `00b_snv_202607A.py` — malha federal vigente SNV 202607A (shapefile em `data/202607A/`) → `data/raw/dnit_snv_202607A_simplificada.geojson` e comparação trecho a trecho `data/processed/snv_202301B_vs_202607A.csv`.
0c. `00c_limites_rotulos.py` — limites das 27 UFs e pontos/nomes/população dos 5.570 municípios (IBGE) para os limites estaduais, os rótulos e a busca do WebGIS → `webgis/data/ufs.geojson`, `webgis/data/municipios_rotulos.json`.
1. `01_process_ibge.py` — produção agrícola (PAM 1612) e rebanho (PPM 3939).
2. `01b_process_comex.py` — exportações por UF × porto (Comex Stat 2025).
3. `02a_trafego_snv.py` — malha SNV 202607A (geometria, superfície, obras) com o VMDa do PNCT 2023 (DNIT, geoserviço público) → camada `trafego_snv_dnit` e associação aos links da rede de simulação.
4. `02_build_model.py` — rede, cenários, matriz O/D, criticidade, camadas do mapa.
5. `02b_ferrovia_observada.py` — fluxo ferroviário **observado** (ANTT/SIADE 2023–2025) e capacidade por trecho (ANTT DR 2025) sobre a rede ferroviária.
5b. `02c_pnl2050.py` — empreendimentos rodoviários do PNL 2050 (eixo nº 3: 1184, 1185, 1064, 1194, 1195) associados aos trechos SNV 202607A e aos links estaduais → `data/geo/pnl2050_empreendimentos.geojson`.
6. `03_static_maps.py` — mapas SVG.
7. `04_od_viz.py` — dados compactos da visualização O/D do WebGIS (arcos, seleção por município, Sankey) → `webgis/data/od_agregado.json`.

Depois: `cp data/geo/*.geojson data/processed/resumo_modelo.json data/processed/indicadores_cenarios.csv webgis/data/`.
