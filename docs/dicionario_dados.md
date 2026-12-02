# Dicionário de dados

Estrutura do projeto e significado de cada arquivo de saída. Classes: OBS, OF, EST, HIP, CEN (ver `relatorio.md`).

## data/raw (brutos, baixados em 30/09/2026)
| Arquivo | Origem |
|---|---|
| `sidra_1612_*.json`, `sidra_3939_bovinos.json` | API SIDRA/IBGE |
| `ibge_malha_{51,15,17,21}.json` | API de malhas do IBGE |
| `EXP_2025.csv`, `URF.csv`, `VIA.csv`, `comexstat_*.json` | MDIC/Comex Stat |
| `dnit_*.json` | Geoserviço DNIT (PNCT 2023 — geometria da rede de simulação e VMDa —, obras, EPL, ANTAQ, ICMBio, terminais/pátios EPL) |
| `dnit_snv_geom_simplificada.geojson` | Geometria SNV 202301B (geoserviço DNIT), baixada por `scripts/00_fetch_snv.py`; usada só para comparar com o SNV 202607A |
| `../202607A/SNV_202607A.*` → `dnit_snv_202607A_simplificada.geojson` | DNIT, SNV 202607A (shapefile, SIRGAS 2000): malha federal vigente, superfície e obras; `scripts/00b_snv_202607A.py` |
| `funai_tis.json` | GeoServer FUNAI |
| `vli_tipa_infografia.pdf` | VLI |

`EXP_2025.csv` (114 MB) pode ser apagado e baixado de novo.

## data/processed
| Arquivo | Conteúdo | Classe |
|---|---|---|
| `producao_municipal.csv` | Município × produto: produção 2025, área, destinos candidatos | OF (+ HIP no destino) |
| `producao_serie_soja_milho.csv` | Série 2015–2025 | OF |
| `producao_subregiao.csv`, `producao_uf.csv` | Agregados | OF |
| `comex_exportacao_uf_porto_2025.csv` | UF × produto × URF × via | OBS |
| `matriz_od.csv` | Cenário × origem × cadeia × produto: t, distâncias, tempo, custo, uso da BR-158 | EST / CEN |
| `indicadores_cenarios.csv` | KPIs C0–C3 | EST / CEN |
| `intervencoes_cenarios.csv` | Alterações de rede por cenário | OF / HIP / CEN |
| `eixo_principal_segmentos.csv` | km por rodovia no eixo Ribeirão Cascalheira → TIPA | EST |
| `br158_trafego_vs_carga.csv` | VMDa DNIT (SNV 202301B) × caminhões modelados por link | OF × EST |
| `trafego_snv_dnit.csv` | Trechos SNV da área com VMDa por sentido, superfície e método de junção | OF |
| `rede_link_vmda_snv.csv` | Link da rede de simulação → trecho SNV → VMDa | OF (associação espacial = EST) |
| `ferrovia_observada_od.csv` | Estação O/D × grupo de produto × ano (TU) e distância na rede | OBS |
| `ferrovia_observada_estacoes_mensal.csv` | Série mensal por par de estações | OBS |
| `criticidade_links.csv` | Índice e componentes por link | EST |
| `parametros_modelo.csv` | Parâmetros | HIP |
| `resumo_modelo.json` | Resumo para o WebGIS | EST / CEN |

## Campos-chave
- `carga_cN_t`: t/ano de soja + milho no link, cenário N.
- `sentido_cN`: +1 = fluxo no sentido da geometria; −1 = contrário.
- `cenario_min` / `cenario_max`: janela de cenários em que o link existe.
- `caminhoes_dia_pico_cN` = carga × FRACAO_PICO / DIAS_PICO / PAYLOAD_T (apenas no sentido carregado).
- `usa_br158` / `km_na_br158`: resultado do caminho mínimo (não é premissa).
- `vmda_dnit`, `vmda_crescente`, `vmda_decrescente` (rede rodoviária): DNIT PNCT 2023. `codigo_snv`, `obra_snv` e a superfície em `classif_superficie`: DNIT SNV 202607A.
- `trafego_snv_dnit`: `codigo_snv` (202607A); `codigo_snv_contagem` (linha da contagem 202301B usada para o VMDa); `superficie` / `superficie_desc` (federal, 202607A: PAV, DUP, IMP, LEN, PLA, TRV); `superficie_fisica` (= estadual coincidente quando a federal é PLA); `obra` (EOP em obras de pavimentação, EOD de duplicação, EOI de implantação); `superficie_202301B`; `metodo_juncao`.
- `pnl2050_empreendimentos`: `id_pnl` (nº do empreendimento no PNL 2050), `empreendimento`, `tipo_intervencao`, `jurisdicao`, `extensao_km` (soma dos trechos associados), `trechos` (códigos SNV 202607A ou links da rede), `correspondencia`, `rotulo` (lon, lat do retângulo). Empreendimento: DADO OFICIAL (PNL 2050, p. 418–419); associação aos trechos: ESTIMATIVA.
- `obs_{ano}_t`, `obs_{ano}_{grupo}_t`, `obs_sentido_{ano}`, `obs_pares_{ano}` (rede ferroviária): fluxo observado ANTT/SIADE roteado na rede EPL; grupos = soja, milho, farelo, fertilizantes, combustiveis, celulose, outros.
- `cap_instalada_trens_dia`, `cap_vinculada_trens_dia`, `cap_ociosa_trens_dia`, `segmento_antt` (rede ferroviária): ANTT, Declaração de Rede 2025.
- `carga_c{N}_t` na rede ferroviária: carga *modelada* da área de estudo no cenário N (não é o fluxo exibido no mapa).
- `criticidade`: média dos componentes `crit_*` disponíveis (0–1).
