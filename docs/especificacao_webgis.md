# Especificação do WebGIS: Corredor BR-158 Multimodal

Aplicação de visualização inspirada, conceitualmente, na interface de rede e fluxos de softwares de modelagem de transporte como o PTV Visum. **Não** faz simulação dentro do navegador: exibe resultados pré-calculados pelo modelo (`scripts/02_build_model.py`).

Protótipo funcional: [`webgis/index.html`](../webgis/index.html). Para rodar:

```bash
python3 -m http.server 8158 --directory webgis
```

---

## 1. Arquitetura

| Camada | Protótipo (v1) | Produção (recomendado) |
|---|---|---|
| Front-end | HTML + Leaflet 1.9 (cdnjs), sem build | MapLibre GL JS + React; estilos vetoriais |
| Dados | GeoJSON estáticos em `webgis/data/` (~3 MB) | PostGIS + tiles vetoriais (Martin / pg_tileserv) + API REST (FastAPI) |
| Modelo | Python (scripts 01–03), rodado offline | Pipeline agendado; versões de cenário em tabela `cenario` |
| Mapa-base | Esri World Light Gray (só a base, sem a camada de rótulos da Esri) + **limites estaduais IBGE** em cinza claro, fixos, abaixo de todas as camadas, com a sigla da UF + **rótulos de municípios IBGE** que surgem aos poucos com o zoom (ver §2.0.2) | Mapa-base vetorial próprio (OpenMapTiles) |

## 2. Funcionalidades (requisitos do estudo)

| Requisito | Implementação no protótipo |
|---|---|
| Visualizar rede multimodal | Camadas `rede_rodoviaria` (geometria PNCT 2023; superfície/obras DNIT SNV 202607A; tráfego DNIT SNV 202301B), `trafego_snv_dnit` (malha federal SNV 202607A + VMDa DNIT; tracejado = não pavimentada ou em obras, pontilhado = planejada), `rede_ferroviaria` (EPL), `estacoes_ferroviarias` (ANTT), `terminais_portos` |
| Ligar/desligar camadas | Painel esquerdo, 10 camadas |
| Modo de análise (acima de Cenário) | Controle segmentado **Central / Geral**. *Central* destaca o eixo BR-158 (MT/PA) → PA-287 → travessia do Araguaia (PA-447/TO-336) → TO-335 → FNS → EFC: a ligação **Redenção → Palmeirante** (PA-287 a leste de Redenção, travessia PA-447/TO-336 e TO-335) em azul-escuro (#071D41); BR-158 e ferrovias do eixo em destaque na cor normal da rede; demais rodovias, ferrovias e fluxos esmaecidos (14% da opacidade), com setas de sentido só no eixo; o mapa enquadra o corredor. *Geral* mostra a rede completa. **Ao carregar, o mapa abre em *Central*, já enquadrado no corredor.** Vale para rede, fluxos e tráfego DNIT; arcos O/D, TIs e municípios não mudam |
| Destacar BR-158 / ferrovia / portos | Caixas no fim da lista de *Camadas* (antes eram os botões "Selecionar"; mesma função). **Cumulativas**. Cada marcação liga ou desliga um destaque permanente: BR-158 em azul-escuro com contorno branco; ferrovia em azul com contorno; portos e ETCs em marcadores com rótulo; TIs com preenchimento âmbar reforçado. Os ativos se somam. Ao ligar, o mapa enquadra o conjunto ativo; o destaque só some com novo clique no mesmo botão |
| Visualizar origem e destino | Caixa **"Fluxos O/D (arcos + Sankey)"** em *Camadas* (ver §2.2) e itens 6–7 do painel do trecho |
| Fluxo de carga com espessura proporcional | Espessura = 1,5 + 16·√(t / tmáx). **Rodovia: fluxo modelado (cenário). Ferrovia: fluxo OBSERVADO ANTT/SIADE (ano selecionado), independente do cenário** |
| Sentido do fluxo | Seta no ponto médio do link (campo `sentido_cN`: +1 = sentido da geometria) |
| Selecionar produto | Botões de **seleção múltipla** **Soja** e **Milho**, ambos ativos ao carregar. Cada um é retirado ou recolocado com um clique; os valores exibidos somam os produtos ativos (campos `soja_cN_t`, `milho_cN_t`, `obs_{ano}_{produto}_t`, produção municipal). Sem nenhum ativo, fluxos e Sankey ficam vazios |
| Selecionar modal | Botões de **seleção múltipla** **Rodoviário** e **Ferroviário**, ambos ativos ao carregar. Rodoviário controla os fluxos rodoviários modelados e as cadeias rodoviária e rodo-hidroviária nos arcos O/D e no Sankey; Ferroviário controla o fluxo ferroviário observado (ANTT) e as cadeias rodoferroviárias |
| Selecionar cenário | Controle segmentado com **Atual** (= C0, situação atual) e **Rodoferroviário** (= C2, corredor integrado: BR-158 pavimentada + contorno + PA-287/travessia/TO-335 + FNS). No mapa, popups, painel e Sankey os cenários aparecem com esses nomes; C0/C2 ficam só nas dicas dos botões e nos documentos. Links fora da janela `cenario_min..cenario_max` são ocultados. C1 e C3 continuam calculados no modelo e no relatório, mas não aparecem no mapa |
| Ano | **Sem seletor no painel** (retirado). O mapa usa sempre 2025: produção municipal IBGE 2025 e fluxo ferroviário observado ANTT 2025. O painel do trecho ferroviário continua mostrando a série 2023–2025. Fluxos rodoviários modelados e VMDa são de ano único (base 2025 / SNV 202301B). |
| Painel ao clicar no trecho | Balão-resumo no mapa + botão "+ Detalhes" que abre o painel de 13 itens à esquerda (§2.0.1) |
| Indicadores | **Retirados do mapa** (v1.3). Os indicadores por cenário continuam em `resumo_modelo.json`, `indicadores_cenarios.csv` e no relatório (§11.2) |

### 2.2 Fluxos origem-destino (botão "Fluxos O/D")

A caixa fica em **Camadas** e se soma aos demais destaques (BR-158, Ferrovia, Portos).

**Com o filtro ativo:**

- **Arcos por sub-região (visão geral).**
  - Até 5 origens (MT-Araguaia Sul, MT-Médio Araguaia, MT-Norte Araguaia, PA-Sul, TO), posicionadas no centróide ponderado pelo excedente de soja + milho.
  - 3 destinos: Itaqui, Barcarena/Vila do Conde e Santos (desenhado até o terminal de Rondonópolis).
  - Os arcos são curvas quadráticas com contorno branco e ponta de seta no destino. Arcos de mesma origem e destino abrem em leque por modal.
  - Espessura = 1,5 + 20·√(t / 5 Mt). Cor por modal: rodoviário #C2410C, rodoferroviário #1E40AF, rodo-hidroviário #0F766E.
  - Pares abaixo de 20 mil t/ano são omitidos.
  - A camada respeita cenário, produto e modal.
- **Origem sob demanda (seleção de zona, como no Visum).**
  - Clicar num município (camada *Produção municipal*) mostra só os arcos dele (pares a partir de 1 mil t/ano).
  - O painel da direita mostra a divisão por cadeia → destino.
  - Um selo "Origem: … ✕" aparece no canto superior direito do mapa.
  - Novo clique no município ou no ✕ limpa a seleção.
  - Com o filtro desativado, o clique num município **ativa o filtro sozinho** e já seleciona aquele município como origem.
- **Diagrama de Sankey (canto inferior direito).**
  - Fluxo Sub-região (ou município selecionado) → cadeia logística → porto, com larguras proporcionais às toneladas e cor pelo modal da cadeia.
  - Acompanha cenário, produto, modal e seleção de município.
  - Botão "Recolher/Abrir" para encolher o cartão.
  - **Arrastável:** o cabeçalho (com pegador ⋮⋮) move o cartão com mouse ou toque. O cartão fica dentro dos limites do mapa, o mapa não se desloca durante o arrasto e a posição fica guardada no navegador.

**Com o filtro desativado:** arcos, cartão do Sankey e seleção de município desaparecem.

- **Dados:** `webgis/data/od_agregado.json`, gerado por `scripts/04_od_viz.py` a partir de `data/processed/matriz_od.csv`.
- **Classificação:** ESTIMATIVA (C0) / CENÁRIO (C1–C3). São fluxos do modelo, não observados.
- **Substitui:** as antigas "linhas de desejo" retas (~150 linhas município × destino × produto × modal).

### Estado de abertura

Ao carregar a página aparece **só o mapa**: o painel de filtros vem recolhido (abre pela aba lateral ou pelo botão *Filtros*) e sempre começa assim, sem lembrar o estado da visita anterior. Camadas ligadas: Fluxo de carga, Sentido do fluxo, Rede rodoviária de simulação, Malha federal SNV 202607A + VMDa DNIT, Ferrovias (FNS/EFC), Terminais e portos e Estações ferroviárias (ANTT). Desligadas: Terras Indígenas, Unidades de Conservação, Produção municipal, Empreendimentos PNL 2050 e as quatro caixas de destaque. *Limpar filtros* volta a essas camadas.

### 2.0 Barra de ferramentas do mapa (canto superior direito)

Quatro botões quadrados brancos (Filtros, Buscar, Legenda, Limpar) (38 px, cantos arredondados, ícone azul-escuro). Ao passar o mouse, o botão fica com contorno azul e mostra uma etiqueta ao lado.

| Botão | Ação |
|---|---|
| **Filtros** (funil) | Abre e fecha o painel de filtros da esquerda, sincronizado com a aba lateral. Fica preenchido em azul-escuro (#071D41) com o painel aberto. |
| **Buscar** (lupa) | Abre o pop-up **Buscar**, ancorado à esquerda da barra e alinhado ao botão, com o campo **"Buscar UF ou município"** (fundo azul-claro, lupa, exemplo no texto de apoio) e o cursor já no campo. Fecha no ×, ao clicar de novo na lupa ou com Esc. |
| **Legenda** (balão com reticências) | Abre o pop-up **Legenda** (fluxos, não pavimentada/em obras, planejada, classes de VMDa DNIT, TI, UC, limite estadual, empreendimento do PNL 2050), ancorado à esquerda da barra e alinhado ao botão. Fecha no ×, ao clicar de novo no botão ou com Esc. Só um pop-up da barra fica aberto por vez. |
| **Limpar filtros** (lixeira; realce vermelho ao passar o mouse) | Volta o mapa ao estado de abertura: desmarca todas as caixas de destaque em *Camadas* (BR-158, Ferrovia, Portos, Fluxos O/D) (inclusive Fluxos O/D e a origem selecionada), fecha o painel do trecho, cenário Atual, Soja + Milho, Rodoviário + Ferroviário, camadas no padrão inicial e modo *Central* enquadrado. Mostra o aviso "Filtros limpos — mapa no estado inicial". Não mexe na posição do cartão do Sankey nem no estado aberto/fechado do painel. |

### 2.0.1 Clique no trecho: balão-resumo → painel à esquerda

1. **Clique em qualquer trecho** (rede rodoviária, fluxo, ferrovia ou camada de tráfego DNIT). Abre um **balão-resumo** no ponto clicado e o trecho fica realçado em amarelo.
   - **Rodovia:** nome (BR-xxx se tiver código SNV federal; senão sigla da UF, ex.: MT-430), trecho SNV início → fim, carga do cenário (total e soja · milho), VMDa DNIT e por sentido, caminhões/dia no pico, situação e extensão, 3 principais origens e 2 principais destinos.
   - **Ferrovia:** trecho ANTT, fluxo observado do ano (total e soja · milho), carga modelada, capacidade ociosa, extensão e principais pares de estações.
   - Um único botão: **+ Detalhes**.
2. **+ Detalhes** fecha o balão e abre o **painel do trecho à esquerda**. O painel desliza por cima do mapa, colado ao painel de filtros, com 380 px de largura. A aba de recolher os filtros e os botões de zoom deslizam para a borda do painel.
3. **Fechar:** botão **×** no canto superior direito do painel (ou tecla Esc). O realce do trecho é removido.
- A coluna direita fixa foi eliminada; o mapa ocupa a largura liberada.
- A seleção de origem (clique em município com Fluxos O/D) usa o mesmo painel à esquerda, com o título "Origem selecionada".
- Fechar o balão sem abrir detalhes também remove o realce.

### 2.0.2 Limites estaduais, rótulos de municípios e busca

- **Limites estaduais:** malha IBGE das 27 UFs (qualidade mínima), linha cinza-clara (#AEB5BF, 1,3 px) num plano próprio abaixo de todas as camadas, sem clique e sem controle no painel (sempre visível). A sigla da UF aparece em cinza translúcido no interior de cada estado.
- **Rótulos de municípios:** 5.570 municípios (IBGE, população do Censo 2022). Aparecem conforme o zoom: a partir do zoom 6, municípios com 150 mil hab. ou mais; 7, 50 mil; 8, 15 mil; 9, 5 mil; 10 em diante, todos. Rótulos que se sobrepõem são omitidos (os mais populosos têm prioridade) e cada rótulo entra com um esmaecimento curto. O ponto do rótulo é um ponto interno do polígono municipal, não a sede urbana.
- **Busca (pop-up da lupa):** campo "Buscar UF ou município". A partir de 2 letras, lista até 8 resultados, sem diferenciar acentos: UF pela sigla ou pelo nome, município pelo nome (os mais populosos primeiro), com a etiqueta "UF" ou "Município". ↑ ↓ escolhem, Enter ou clique leva ao local: UF é enquadrada e contornada em azul; município recebe zoom 10, um marcador pulsante e o rótulo destacado. Apagar o texto ou *Limpar filtros* remove o destaque.
- Dados: `webgis/data/ufs.geojson` e `webgis/data/municipios_rotulos.json`, gerados por `scripts/00c_limites_rotulos.py`.

### 2.0.4 Celular e tablet (até 900 px de largura)

- **Mapa em tela cheia** abaixo de uma faixa de título compacta (título em até duas linhas; em telas de até 420 px o nome "Ministério dos Transportes" passa para o topo do painel de filtros).
- **Filtros em gaveta:** o painel desliza da esquerda sobre o mapa (até 320 px ou 86% da largura), com um véu escuro atrás; fecha tocando no véu, na aba lateral ou no botão Filtros. Começa fechado.
- **Detalhes do trecho:** folha inferior com 72% da altura da tela e cantos arredondados; fecha no ×.
- **Pop-ups** (busca, legenda, balão do trecho) com largura limitada à tela; botões da barra com 36 px e sem etiquetas flutuantes em telas pequenas; o cartão do Sankey fica oculto.

### 2.0.3 Empreendimentos do PNL 2050

- Camada **"Empreendimentos PNL 2050"** (em *Camadas*, **desligada ao abrir**; os retângulos só aparecem quando a caixa é marcada): um retângulo roxo (#5B2A86, texto branco) com o rótulo **"nº-PNL"** (ex.: `1184-PNL`) no meio do trecho de cada empreendimento do Eixo de Transporte Rodoviário nº 3 no corredor: 1184 (pavimentação do contorno da TI Marãiwatsédé), 1185 (BR-158/155 do fim do contorno a Marabá), 1064 (BR-158/MT Água Boa–Bom Jesus do Araguaia), 1194 (PA-287/PA-447) e 1195 (TO-336/TO-335).
- Ao passar o mouse, o trecho do empreendimento ganha um realce roxo; o clique abre o balão com nome, jurisdição, tipo de intervenção, extensão e trechos associados.
- A associação trecho ↔ empreendimento é ESTIMATIVA (o PNL cita só os pontos extremos, p. 418–419). Dados: `webgis/data/pnl2050_empreendimentos.geojson`, gerado por `scripts/02c_pnl2050.py`.

### 2.1 Painel do trecho (13 itens)

Organização (v1.3):
- **Cabeçalho:** tipo do trecho (rodoviário/ferroviário), nome em destaque (ex.: "BR-158 / MT"), trecho SNV "início → fim" ou trecho ANTT, selos (pavimentação, código SNV, uso da capacidade) e botões **Centralizar no mapa** e **× Fechar**.
- **Três indicadores rápidos:**
  - rodovia: VMDa DNIT · carga modelada do cenário · índice de criticidade;
  - ferrovia: fluxo observado ANTT do ano · carga modelada · capacidade ociosa.
- **Os 13 itens em seções recolhíveis:** Trecho (1–3), Tráfego e carga (4–8), Diagnóstico (9–11) e Cenários (12–13). As fontes de cada camada **não aparecem no painel**: ficam documentadas em `docs/fontes.csv`, `docs/dicionario_dados.md` e `docs/relatorio.md` (e no campo `fonte` dos GeoJSON). **Todas começam recolhidas**: o painel abre só com cabeçalho, cartões-resumo e os títulos das seções; o usuário expande a que quiser. As seções abertas se mantêm ao trocar cenário, produto, modal ou ano no mesmo trecho e voltam a fechar ao abrir outro trecho. Mini-gráficos de barras mostram o VMDa por sentido, o fluxo ferroviário 2023–2025 e a carga C0–C3.
- **Realce:** o trecho selecionado fica em amarelo (#FFCD07) com contorno branco no mapa até o painel ser fechado.
- **Camada de tráfego DNIT:** o clique abre o link correspondente da rede de simulação ou, se não houver, uma ficha SNV simplificada.
- **Ordem de desenho:** polígonos (municípios, TIs, UCs) ficam sempre abaixo das linhas, para que o clique chegue aos trechos. Arcos O/D compartilham o mesmo canvas da rede.

| # | Item | Campo(s) de origem |
|---|---|---|
| 1 | Identificação | `id`, `rodovia`/`ferrovia`, `uf`, `tipo`, `linha` |
| 2 | Extensão | `extensao_km` |
| 3 | Situação | `pavimentada`, `velocidade_kmh`, `classif_superficie`, `cenario_min/max`, `bitola`, `operador`, `segmento_antt`, `cap_*_trens_dia` |
| 4 | Tráfego | Rodovia: `vmda_dnit`, `vmda_crescente/decrescente`, `codigo_snv` (OF) + `caminhoes_dia_pico_cN` (EST). Ferrovia: `obs_{ano}_t` 2023–2025 (OBS) |
| 5 | Cargas associadas | Rodovia: `carga_cN_t`, `soja_cN_t`, `milho_cN_t`. Ferrovia: `obs_{ano}_{grupo}_t` (OBS) + `carga_cN_t` (carga modelada da área) |
| 6 | Origem | `origens_cN` (municípios, modelo); na ferrovia também `obs_pares_{ano}` (pares de estações, ANTT) |
| 7 | Destino | `destinos_cN` (4 maiores destinos × cadeia) |
| 8 | Modal | rodoviário / ferroviário |
| 9 | Gargalos | regras sobre `crit_*` + `criticidade` |
| 10 | Interferências territoriais | `ti_intersecta`, `ti_ate_10km`, `uc_intersecta` |
| 11 | Oportunidades | regras: não pavimentado, ganho de carga no C2, leito na TI |
| 12 | Cenário atual | `carga_c0_t` |
| 13 | Cenário futuro | `carga_c2_t` e variação % sobre o C0 (barras C0 × C2) |
| — | Fontes (fora do painel) | Campo `fonte` dos GeoJSON + `docs/fontes.csv`, `docs/dicionario_dados.md`, `docs/relatorio.md` |

Toda informação exibida leva a etiqueta de classe (DADO OFICIAL / ESTIMATIVA / CENÁRIO).

## 3. Estrutura de dados para implementação

### 3.1 Modelo relacional (PostGIS)

```
zona (cod_ibge PK, municipio, uf, subregiao, geom_poligono, geom_centroide)
producao (cod_ibge FK, produto, ano, valor, unidade, fonte, classificacao)
no (id PK, tipo {rodo, ferro, terminal, porto}, nome, geom)
link (id PK, modo, codigo, uf, tipo, extensao_km, velocidade_kmh, pavimentada,
      vmda, classif_fonte, no_a FK, no_b FK, cenario_min, cenario_max, fonte, geom)
terminal (id PK, no_rodo FK, no_ferro FK, operador, capacidade_t_ano, movimentacao_t_ano, ano_dado, fonte)
cenario (id PK, nome, descricao, parametros jsonb)
intervencao (id PK, cenario_id FK, link_id FK, acao {criar, remover, alterar}, atributos jsonb, classificacao)
fluxo_od (cenario_id, cod_origem FK, destino, cadeia, produto, toneladas, dist_rod_km,
          dist_outro_km, tempo_h, custo_r_t, usa_br158, km_br158, classificacao)
carga_link (cenario_id, link_id, produto, toneladas, sentido)
criticidade (link_id, cenario_id, componente, valor, peso)
restricao (id, tipo {TI, UC, APP}, nome, situacao, atributos jsonb, fonte, geom)
fonte (id PK, orgao, titulo, ano, url, data_consulta, metodologia, limitacao)
```

Chaves de classificação: `classificacao ∈ {OBS, OF, EST, HIP, PROJ, CEN}`, obrigatória em `producao`, `fluxo_od`, `carga_link` e `terminal`.

### 3.2 Arquivos GeoJSON atuais (v1)

| Arquivo | Geometria | Campos principais |
|---|---|---|
| `rede_rodoviaria.geojson` | LineString | `id, rodovia, uf, tipo, extensao_km, pavimentada, velocidade_kmh, vmda_2023, cenario_min, cenario_max, carga_c0..c3_t, soja_*, milho_*, sentido_c*, caminhoes_dia_pico_c*, origens_c*, destinos_c*, criticidade, crit_*, ti_*, uc_intersecta, fonte` |
| `rede_ferroviaria.geojson` | LineString | `id, ferrovia, linha, operador, bitola, extensao_km, obs_{ano}_t, obs_{ano}_{grupo}_t, obs_sentido_{ano}, obs_pares_{ano}, segmento_antt, cap_instalada/vinculada/ociosa_trens_dia, cap_uso_pct, carga_c* (modelo), origens_c*, destinos_c*` |
| `terminais_portos.geojson` | Point | `id, nome, tipo, operador, precisao, dados, dist_ferro_itaqui_km, carga_modelada_c0/c2/c3_t` |
| `municipios_area_estudo.geojson` | Polygon | `cod_ibge, municipio, uf, subregiao, soja_t, milho_t, algodao_t, bovinos_cab, soja_AAAA, milho_AAAA` |
| `zonas_producao.geojson` | Point | centróides e excedente modelado |
| `od_agregado.json` | JSON | `campos`, `linhas` [cen, cod, subregiao, destino, cadeia, modal, produto, t], `municipios` (nome, sub-região, centróide), `subregioes` (centróide ponderado), `destinos` |
| `linhas_desejo_od.geojson` | LineString | (legado; não usado pelo mapa desde a v1.2) |
| `terras_indigenas.geojson` | Polygon | `nome, etnia, municipios, fase, modalidade, area_ha` |
| `unidades_conservacao.geojson` | Polygon | `nome, categoria, grupo, jurisdicao` |
| `trafego_snv_dnit.geojson` | LineString | `codigo_snv, codigo_snv_contagem, br, uf, local_inicio, local_fim, km_inicio, km_fim, superficie, superficie_desc, superficie_fisica, obra, estadual_coincidente, superficie_202301B, vmda_crescente, vmda_decrescente, vmda_total, linhas_na_fonte, metodo_juncao, fonte` (malha SNV 202607A; VMDa da contagem SNV 202301B) |
| `estacoes_ferroviarias.geojson` | Point | `nome, km_oficial, metodo_localizacao, saida_{ano}_t, entrada_{ano}_t, saida_{grupo}_{ano}_t, serie_mensal_saida_t` |

## 4. Identidade visual

- **Faixa de título** (topo, fundo branco, sombra para dar profundidade): à esquerda, "Análise do Corredor Logístico **BR-158** / Arco Norte", com "BR-158" em destaque (selo azul #1351B4); à direita, "MINISTÉRIO DOS TRANSPORTES".
- **Painéis laterais** com a mesma identidade:
  - fundo branco e sombra projetada sobre o mapa;
  - títulos de seção em azul-escuro (#071D41), com marcador azul (#1351B4);
  - seletores com borda cinza e seta azul; caixas de marcação em azul;
  - botões arredondados com contorno azul;
  - etiquetas (fonte/classificação) em azul claro (#DBE8FB);
  - indicadores num cartão cinza-claro, com valores em negrito alinhados à direita;
  - foco de teclado em âmbar (#C2850C), como no Design System gov.br.
  - Os painéis ficam sempre claros, inclusive no modo escuro do sistema.
- **Tipografia:** Inter (Google Fonts); reserva: system-ui.
- **Uso do nome do órgão:** a menção ao Ministério identifica o contexto institucional do estudo. Antes de circular fora da equipe, confirmar com a área de comunicação do órgão o uso do nome e da marca.

## 5. Simbologia

| Elemento | Estilo |
|---|---|
| Rodovia pavimentada / não pavimentada | Cinza contínuo / tracejado 4-3 |
| Fluxo rodoviário | Laranja (#c2410c), espessura √t |
| VMDa DNIT | Classes 0–1.000 / 1.000–2.500 / 2.500–5.000 / 5.000–10.000 / 10.000+; tracejado = não pavimentado ou em implantação |
| Fluxo ferroviário observado | Azul (#1e40af), espessura √t; estações com círculo ∝ √(saída) |
| TI | Âmbar com contorno; tooltip com povo e fase |
| UC | Verde tracejado |
| Produção | Coroplético verde, opacidade ∝ √(t) |

## 6. Evolução prevista

1. Filtros por sub-região de origem (*select link / select zone*, como no Visum: clicar num município e ver só os seus caminhos).
2. Análise *flow bundle*: clicar num link e ver todas as origens e destinos que passam por ele (os dados já existem em `origens_c*`).
3. Carregar resultados de novos cenários sem reprocessar o front-end (API `/cenarios/{id}/cargas`).
4. Comparação lado a lado (C0 × Cn) com mapa de diferença.
5. Série temporal quando houver contagens mensais do PNCT e fluxos por ano.
6. Controle de acesso para camadas sensíveis (aldeias, se autorizadas pelas comunidades e pela FUNAI).
