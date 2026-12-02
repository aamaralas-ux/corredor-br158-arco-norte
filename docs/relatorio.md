# Corredor logístico BR-158/MT · Redenção/PA · PA-287/TO-335 · Palmeirante/TO · Ferrovia Norte-Sul

**Estudo técnico e geoespacial: diagnóstico, fluxos, restrições, cenários e base para WebGIS**
Versão 1.2 · dados consultados em 30/09/2026 · v1.2: malha federal, superfície e obras pelo **SNV 202607A** (DNIT); VMDa do PNCT 2023 (DNIT, geoserviço público) · v1.1: fluxo ferroviário observado ANTT; terminal de Palmeirante na coordenada oficial · área: Vale do Araguaia (MT), sul do Pará, centro-norte do Tocantins

---

## Convenção de classificação (vale para todo o documento)

| Código | Classe | Significado neste estudo |
|---|---|---|
| **OBS** | DADO OBSERVADO | Medição direta de um fenômeno (contagem, registro aduaneiro de embarque). |
| **OF** | DADO OFICIAL | Publicado por órgão público ou pelo operador concessionário sobre a própria operação. |
| **EST** | ESTIMATIVA | Resultado de cálculo feito neste estudo sobre dados oficiais (medição em rede, modelo C0). |
| **HIP** | HIPÓTESE | Premissa adotada por falta de dado; precisa ser validada. |
| **PROJ** | PROJEÇÃO | Extrapolação temporal (não usada nesta versão, por falta de base calibrada). |
| **CEN** | CENÁRIO | Resultado condicionado a uma intervenção que ainda não existe (C1–C3). |

Todo número do modelo depende dos parâmetros em [`data/processed/parametros_modelo.csv`](../data/processed/parametros_modelo.csv). Eles são **HIPÓTESES não calibradas**. As participações modais e os volumes por rota servem para comparar cenários entre si, **não** para descrever o que acontece hoje.

---

## 0. Sumário executivo

**Pergunta central:** quais cargas podem usar o corredor BR-158 → Redenção → Palmeirante → FNS, de onde vêm, para onde vão, por quais modais seguem hoje, o que limita esse fluxo e como a infraestrutura pode mudar a logística do território?

1. **A carga relevante é grão, e ela cresceu rápido.** Em 2025, os 46 municípios da área produziram **11,5 Mt de soja** e **8,8 Mt de milho** (OF, IBGE/PAM). Entre 2015 e 2025, a soja do Norte Araguaia mato-grossense cresceu **3,8×** e o milho **5,5×**. No sul do Pará, os fatores foram **6,8×** e **11×**. Há ainda **10,6 milhões de bovinos** (OF, IBGE/PPM 2025). Não há dado público de origem-destino para gado nem para carne.
2. **Como as exportações saem hoje (OBS, Comex Stat 2025):**
   - **Tocantins:** 92% da soja e 99% do milho saem por São Luís (Itaqui). É o padrão da FNS.
   - **Pará:** a soja sai 54% por Belém/Barcarena e 34% por São Luís.
   - **Mato Grosso:** só **7,2%** da soja sai por São Luís. O restante vai para Santos (46%), Belém/Barcarena (22%), Manaus (11%) e Santarém (7%).
   - A área de estudo ainda não está integrada ao eixo ferroviário do Maranhão na proporção em que o Tocantins está.
3. **A BR-158/MT é o gargalo de acesso, não o de capacidade.** Segundo o SNV 202607A do DNIT (situação física) e o VMDa do PNCT 2023 (DNIT):
   - o traçado atual tem **125,5 km não pavimentados** (do fim da pavimentação, perto de Porto Alegre do Norte, até Alô Brasil); destes, **12,0 km estão "em obras de pavimentação"** (158BMT0205, km 200,5–212,5) (OF);
   - o contorno aparece em cinco trechos `158CMT10xx` (**184,8 km**): **75,9 km "em obras de pavimentação"** (158CMT1005 e 1010, do Posto Luizinho ao acesso nordeste de Alto Boa Vista), 1,4 km implantado e **107,5 km "planejados"** (158CMT1015 e 1020, até Alô Brasil). No SNV 202301B, os 189,9 km do contorno constavam todos como "implantados" (OF);
   - nos trechos pavimentados, o VMDa fica entre **1.225 e 2.383 veículos/dia** (OF), na BR-158/MT e de 1.264 a 1.680 na BR-158/PA;
   - os trechos não pavimentados e o contorno **não têm VMDa na fonte**.
4. **Três números que não devem ser confundidos:**
   - **195,42 km:** contorno da TI Marãiwatsédé, lotes A + B (OF, DNIT);
   - **~30 km em obras:** vem das imagens de referência e **não foi confirmado**. O dado oficial mais recente é a entrega de **12 km** em maio/2026. O SNV 202607A registra **87,9 km da BR-158/MT com obra de pavimentação** (12,0 no traçado atual + 75,9 no contorno), o que indica frentes contratadas, não extensão concluída;
   - **~303 km:** ligação Redenção–Palmeirante citada. Na rede de simulação, dá **≈242 km até o Terminal Integrador de Palmeirante** (localização oficial DNIT/EPL) e **≈287 km até a sede de Palmeirante** (EST). Nenhum documento oficial de 2024–2026 trata essa ligação como projeto (ver [`linha_documental.md`](linha_documental.md)).
5. **O contorno da TI é mais longo que o traçado atual.** O traçado atual tem ~107 km sem pavimento, com ~44,6 km dentro da TI (EST, geometria). O contorno tem 195,42 km pavimentados. No eixo Ribeirão Cascalheira→Palmeirante, isso **acrescenta ~64 km** (418 → 482 km na BR-158/MT, EST). Com os parâmetros adotados, o ganho de custo do pavimento é quase anulado pela distância extra. O benefício do C1 está em **confiabilidade na chuva, segurança, tempo e retirada do tráfego pesado de dentro da TI**, que o modelo de custo não captura.
6. **A ferrovia já é usada, e o dado é observado.** Pela produção origem-destino da ANTT (SIADE), a estação de Palmeirante enviou **4,44 / 5,87 / 4,79 Mt** de soja e milho a Ponta da Madeira/Itaqui em 2023/2024/2025 (OBS). Recebeu **0,39 / 0,35 / 0,56 Mt** de fertilizantes e combustíveis. A FNS tramo norte transportou **13,6 / 17,5 / 14,0 Mt** no total.
7. **A travessia do Araguaia e a PA-287 destravam a integração com a FNS.** No C2, a carga modelada da área de estudo pelo terminal de Palmeirante sobe de **3,1 para 5,2 Mt/ano** (CEN). Isso cabe na capacidade oficial:
   - carregamento de **20.000 t/dia** no terminal, ≈7,2 Mt/ano (EST sobre OF, ANTT 2025);
   - capacidade ociosa de 2,8 trens/dia por sentido no trecho Gavião–Palmeirante.
   - O trecho mais apertado da FNS (Fazenda Maravilha–Porto Franco, **1,64 trem/dia ocioso**, ≈4,4 Mt/ano, EST) passa a ser o **próximo gargalo** se a demanda crescer além disso.
8. **A redistribuição multimodal (C3) é sensível à tarifa ferroviária.** Com 15% de redução tarifária e 25% de redução no transbordo, a participação rodoferroviária vai de **61% para 81%** e a carga para Itaqui de **7,9 para 11,4 Mt/ano** (CEN). Esse resultado vale como indicação de sensibilidade, não como previsão.
9. **Terras Indígenas: território, não obstáculo.** Oito TIs (sete regularizadas e uma declarada) estão a menos de 15 km das rodovias do eixo (FUNAI). A BR-158 corre junto ao limite da **TI Pimentel Barbosa** (Xavante) e cruza a **TI Marãiwatsédé** (Xavante, 165.241 ha, regularizada). Qualquer cenário exige consulta livre, prévia e informada (Convenção 169/OIT) e cumprimento das condicionantes do licenciamento.
10. **Para virar modelo de demanda, faltam dados:** matrizes O/D do PNL, contagens classificadas por categoria na BR-158/MT, fretes observados, tarifas ferroviárias, pesquisa de origem municipal da carga nos terminais e registros de GTA para bovinos. Ver §16.
11. **Correção da v1.1:** a versão 1.0 posicionou o terminal de Palmeirante ~35 km ao norte do local real. A coordenada oficial (DNIT/EPL `vw_epl_terminais`) coincide com o km 451 da FNS publicado pela ANTT. Com isso, Palmeirante→Itaqui mede **973 km** na rede (oficial: 451 + ~524 = ~975 km) e o eixo rodoviário ficou ~45 km mais curto.

---

## 1. Escopo, área de estudo e método geral

**Eixo principal:** Ribeirão Cascalheira/MT → BR-158/MT → Redenção/PA → PA-287 → travessia do Araguaia → TO-335 → Palmeirante/TO (TIPA) → FNS → Açailândia/MA → EFC → Porto do Itaqui/MA.

**Área de estudo (zonas):** 46 municípios agrupados em 5 sub-regiões analíticas (HIP, agrupamento de trabalho):

| Sub-região | Municípios |
|---|---|
| MT-Araguaia Sul | Querência, Canarana, Água Boa, Nova Xavantina, Cocalinho, Novo São Joaquim, Nova Nazaré |
| MT-Médio Araguaia | Ribeirão Cascalheira, Bom Jesus do Araguaia, Alto Boa Vista, São Félix do Araguaia |
| MT-Norte Araguaia | Porto Alegre do Norte, Confresa, Vila Rica, Santa Terezinha, Canabrava do Norte, São José do Xingu, Santa Cruz do Xingu, Luciara, Novo Santo Antônio, Serra Nova Dourada |
| PA-Sul | Santana do Araguaia, Santa Maria das Barreiras, Redenção, Conceição do Araguaia, Floresta do Araguaia, Cumaru do Norte, Pau D'Arco, Rio Maria, Xinguara, Sapucaia |
| TO | Palmeirante, Colinas do Tocantins, Couto Magalhães, Pequizeiro, Juarina, Bernardo Sayão, Arapoema, Colméia, Itaporã do Tocantins, Goianorte, Guaraí, Araguaína, Pedro Afonso, Campos Lindos, Porto Nacional |

**Método (modelo de 4 etapas simplificado, inspirado em Visum):**

1. **Oferta:**
   - **Rodovia:** grafo com 4.400 links. A **geometria e a topologia** vêm do PNCT/DNIT 2023, única base roteável com rodovias estaduais e conectores. A **superfície e as obras** das rodovias federais vêm do **SNV 202607A** (DNIT) e o **tráfego (VMDa)** do PNCT 2023 (DNIT), associados a 834 links (`scripts/00b_snv_202607A.py` e `scripts/02a_trafego_snv.py`).
   - **Ferrovia:** grafo DNIT/EPL (FNS, EFC e ramal de Itaqui em bitola larga). Terminais e pátios nas coordenadas oficiais DNIT/EPL.
2. **Geração:** excedente = produção IBGE 2025 × fração que sai do município (HIP: soja 100%, milho 70%).
3. **Escolha de cadeia:** cada município escolhe entre 5 cadeias (6 no C3) por **logit multinomial** sobre custo generalizado (R$/t).
4. **Alocação:** tudo-ou-nada no caminho de menor custo. **A associação de uma carga à BR-158 é resultado do caminho mínimo na rede oficial**, não da proximidade geográfica.
5. **Ferrovia observada:** o fluxo ferroviário **mostrado no mapa** não é o modelado. É a produção origem-destino da ANTT (2023–2025), roteada estação a estação na rede EPL (`scripts/02b_ferrovia_observada.py`). O modelo continua calculando a carga *adicional* de cada cenário, que aparece no painel.

O código está em [`scripts/`](../scripts) e é reprodutível a partir dos dados brutos em `data/raw/`.

---

## 2. Consistência dos três números do projeto

| # | Número | O que é | Fonte / ano | Classe | Observação |
|---|---|---|---|---|---|
| A | **195,42 km** | Implantação e pavimentação do **novo traçado** da BR-158/MT contornando a TI Marãiwatsédé. Lote A: 93,99 km (km 0–93,99; contrato 11 00485/2020, Consórcio Construcap-Egis). Lote B: 101,43 km (km 93,99–195,42; contrato 11 00159/2022, Consórcio Bandeirantes-Destesa-RTA). | DNIT, camada `OBRAS_DIRETAS` (geoserviço), 2026; Agência Gov/DNIT, 21/05/2026 | OF | Geometria oficial dos lotes: 3 a 5 km a leste da TI. **86 km** do Lote A têm licença ambiental (Ibama, jan/2025). O Lote B estava em fase de projeto em maio/2026. |
| B | **~30 km "em obras"** | Informação das imagens fornecidas | Imagens de referência (não recebidas nesta sessão) | **Não confirmado** | O dado oficial verificável mais recente é a entrega de **12 km pavimentados** entre Porto Alegre do Norte e o Posto Luizinho (DNIT, 21/05/2026). Os 30 km podem corresponder a uma frente ativa dentro dos 86 km licenciados do Lote A (HIP). É preciso confirmar no boletim de medição do DNIT. |
| C | **~303 km** | Ligação Redenção/PA → Palmeirante/TO por PA-287 + travessia do Araguaia + TO-335 | Informação do escopo; **sem documento oficial 2024–2026** | Citado | Medido na rede de simulação: PA-287 94,3 km + travessia (PA-447/TO-336) 18,1 km + TO-335 129,8 km = **≈242 km até o terminal de Palmeirante** (coordenada oficial). Até a sede de Palmeirante (TO-335 completa + TO-226), **≈287 km** (EST). |

**Esses três números não são o mesmo projeto.** A e B ficam na BR-158/MT (federal, DNIT). C fica em rodovias estaduais do Pará e do Tocantins, mais uma travessia interestadual do Rio Araguaia.

---

## 3. Etapa 1 — Caracterização da rede multimodal

### 3.1 Rodovias

**Federais: malha e situação física pelo DNIT SNV 202607A** (shapefile `data/202607A/`, `scripts/00b_snv_202607A.py`); **VMDa pelo PNCT 2023 do DNIT** (geoserviço público, links da rede PNCT 2023). Cada trecho 202607A recebe a média do VMDa dos links PNCT da mesma BR sobre o seu eixo, ponderada pela extensão sobreposta (sobreposição mínima de 30%).

| Rodovia / UF | Trechos SNV 202607A | Extensão existente (km) | Não pavimentada (km) | Em obras de pavimentação (km) | Planejada (km) | VMDa (veíc./dia, total dos 2 sentidos) | Trechos existentes sem VMDa | Papel no corredor | Classe |
|---|---:|---:|---:|---:|---:|---|---:|---|---|
| BR-158/MT | 40 | 880 | 202,8 (125,5 no traçado atual + 77,3 do contorno) | 87,9 (12,0 + 75,9 do contorno) | 117,7 (107,5 do contorno + 10,2 do contorno de Nova Xavantina) | 1.225 – 2.383 | 12 | Tronco de acesso do Vale do Araguaia | OF |
| BR-158/PA | 16 | 302 | 0 | 0 | 588 (Altamira–Redenção) | 1.264 – 1.680 | 1 | Divisa MT/PA → Redenção | OF |
| BR-155/PA | 5 | 344 | 0 | 0 | 0 | 1.382 – 3.824 | 0 | Redenção → Marabá (concorrente/alimentador) | OF |
| BR-242/MT | 25 | 572 | 299,1 | 0 | 264,5 | 574 – 577 (trechos planejados sobre rodovia estadual) | 17 | Transversal | OF |
| BR-153/TO | 54 | 801 | 0 | 0 | 2,2 | 1.162 – 8.727 | 0 | Belém–Brasília; alimentadora da FNS | OF |
| BR-163/MT | 82 | 1.126 | 11,3 | 11,3 | 43,0 | 2.359 – 9.919 | 16 | Corredor concorrente | OF |
| BR-070/MT | 55 | 781 | 0 | 0 | 21,4 | 1.458 – 12.160 | 14 | Ligação Araguaia sul → Barra do Garças/Cuiabá | OF |

*Leitura:* "existente" exclui os trechos planejados (PLA). "Não pavimentada" inclui os trechos em obras de pavimentação, que continuam sem pavimento até a entrega. Trechos do SNV 202607A sem link PNCT com VMDa sobre o eixo (segmentos novos, não pavimentados e coincidências entre BRs) ficam **sem VMDa**.

**Estaduais (sem VMDa federal; geometria e superfície do PNCT 2023):**

| Rodovia | Extensão na rede (km) | Não pavimentada (km) | Papel | Classe |
|---|---:|---:|---|---|
| PA-287 | 148 | 53 | Redenção → Conceição do Araguaia (leste) e Redenção → Cumaru do Norte (oeste) | OF (rede) |
| PA-447 / TO-336 (travessia) | 18 | 18 | Conceição do Araguaia ↔ Couto Magalhães. **Ponte ou balsa: a confirmar** | OF (rede) / HIP (natureza) |
| TO-335 | 166 | 0 | Couto Magalhães → Colinas → terminal de Palmeirante (km ~130) → Palmeirante | OF (rede) |

*Metodologia:* na área de estudo, o SNV 202607A tem 1.085 trechos; 701 recebem VMDa do PNCT 2023 por sobreposição espacial com links da mesma BR. A comparação trecho a trecho entre as duas versões está em [`snv_202301B_vs_202607A.csv`](../data/processed/snv_202301B_vs_202607A.csv).
*Limitações:*
- O PNCT não informa, por link, se o VMDa é contagem direta ou expansão/modelagem.
- O geoserviço público não traz a classificação veicular por sentido. Pedir ao DNIT as contagens classificadas (ver §16).
- Um trecho que cobre vários links recebe a média ponderada; links "Não Simuláveis" (sem pavimento, conectores) não têm VMDa.

### 3.2 Ferrovias (DNIT/EPL, bitola larga)

| Segmento | Operador | Extensão medida (km) | Classe |
|---|---|---:|---|
| FNS Açailândia–Porto Nacional (tramo norte) | VLI | parte do grafo | OF (geometria) |
| FNS Porto Nacional–Estrela d'Oeste (tramo central/sul) | Rumo Malha Central (1.537 km) | — | OF (imprensa, secundária) |
| EFC Açailândia–Ponta da Madeira | Vale | parte do grafo | OF (geometria) |
| **Palmeirante → Itaqui** (FNS + EFC) | VLI + Vale | **973** (oficial: 451 km FNS + ~524 km EFC) | EST (geometria EPL) / OF (km ANTT) |
| TIPN Porto Nacional → Itaqui | VLI + Vale | 1.244 | EST |
| Açailândia → Itaqui | Vale | 524 | EST |
| Marabá → Itaqui (EFC) | Vale | 745 | EST |

*Notas técnicas:*
- A base EPL tem descontinuidades entre feições (FNS a 8,77° S; junção FNS×EFC em Açailândia). Elas foram costuradas com links de até 8 km.
- O Tronco São Luís da FTL (**bitola métrica**) foi excluído por não ser compatível com a FNS/EFC.
- O tronco Açailândia–Porto Nacional mede **720,1 km** na geometria EPL, contra **722,5 km** oficiais (ANTT). Os pátios foram localizados por referência linear sobre esse tronco; o de Palmeirante (km 451) coincide com a coordenada oficial do terminal.

**Capacidade oficial por trecho (ANTT, Declaração de Rede 2025, pares de trens/dia por sentido):**

| Trecho | Instalada | Utilizada | Ociosa |
|---|---:|---:|---:|
| Gavião (km 404) – Palmeirante (km 451) | 6,66 | 3,89 | 2,77 |
| Palmeirante (km 451) – Pratinha (km 500) | 6,21 | 2,65 | 3,56 |
| Imperatriz (km 92) – Fazenda Maravilha (km 143) | 5,00 | 3,26 | 1,74 |
| **Fazenda Maravilha (km 143) – Porto Franco (km 200)** | 4,90 | 3,26 | **1,64** (mais apertado) |
| Aguiarnópolis (km 217) – Brejão (km 273) | 5,58 | 3,89 | 1,69 |

Trem-tipo de grãos Palmeirante → Açailândia: 79 vagões, **7.520 t úteis**. A tabela completa está em [`docs/referencias/extraidos/fnstn_capacidade_trechos_2025.csv`](referencias/extraidos/fnstn_capacidade_trechos_2025.csv); cada link ferroviário do mapa traz a capacidade do seu trecho.

### 3.3 Terminais, portos e hidrovias

| Nó | Tipo | Dado disponível | Fonte / ano | Classe |
|---|---|---|---|---|
| **TIPA — Terminal Integrador Palmeirante (VLI)** | Rodoferroviário | Movimentação **4,3 Mt (2024)**; armazenagem 240 mil t (90 mil de grãos + 150 mil de fertilizantes); 230 ha; 3 empresas instaladas; fundação 2016; acesso direto pela TO-335 | VLI, infográfico "Complexo TIPA", 2025 | OF (operador) |
| TIPA — capacidade de carregamento | — | **20.000 t/dia** (208 vagões/dia; soja e milho). Na mesma estação, Nova Agri: 7.680 t/dia | ANTT, Declaração de Rede 2025 | OF |
| Estação Palmeirante — movimentação observada | — | Saída: 4,44 / 5,87 / 4,79 Mt; entrada: 0,39 / 0,35 / 0,56 Mt (2023/24/25) | ANTT/SIADE | **OBS** |
| TIPA — "até 3,4 Mt/ano" | — | Número antigo | Imprensa | Desatualizado; substituído pelos dois acima |
| Operação COPI (MA) ↔ TIPA (fertilizantes) | Retorno ferroviário | Capacidade inicial de 1,5 Mt/ano | Imprensa | OF-secundária |
| TIPN — Porto Nacional (VLI) | Rodoferroviário | Carregamento de 14.688 t/dia (soja/milho). Saída observada 2025: 3,38 Mt de soja + 0,49 Mt de milho | ANTT DR 2025; ANTT/SIADE | OF / OBS |
| Porto do Itaqui (São Luís/MA) | Porto organizado | Grãos: **11,55 Mt (2021) → 20,14 Mt (2025)**; TPSL: 5,8 Mt (2025) | EMAP/VLI via imprensa, 2026 | OF-secundária |
| Barcarena / Vila do Conde (PA) | Porto organizado | Exportações registradas na URF "ALF Belém" | Comex Stat | OBS |
| Miritituba (Itaituba/PA) | ETCs (Cianport, Hidrovias do Brasil, Terfron, ABI, ATEM) | Localização | ANTAQ (geoserviço DNIT) | OF |
| Santarém (PA) | Porto organizado | Localização | ANTAQ | OF |
| Hidrovia Tapajós–Amazonas | Hidrovia | Distância Miritituba→Barcarena ≈ geodésica × 1,30 | — | EST/HIP |
| Hidrovia Araguaia–Tocantins | — | **Não considerada navegável para comboios de grãos** no trecho de interesse nesta versão | — | HIP (validar com ANTAQ/DNIT) |

---

## 4. Etapa 2 — Produção de cargas

### 4.1 Totais por sub-região (IBGE/PAM e PPM, 2025, DADO OFICIAL)

| Sub-região | Soja (t) | Milho (t) | Algodão em caroço (t) | Bovinos (cab.) |
|---|---:|---:|---:|---:|
| MT-Araguaia Sul | 4.280.408 | 3.300.900 | 323.895 | 1.822.777 |
| MT-Médio Araguaia | 2.300.600 | 2.137.286 | 110.815 | 786.492 |
| MT-Norte Araguaia | 2.671.464 | 1.880.956 | 1.932 | 1.892.409 |
| PA-Sul | 1.421.103 | 770.422 | 1.260 | 4.292.549 |
| TO (eixo TO-335/FNS) | 799.731 | 736.936 | 11.708 | 1.804.560 |
| **Total** | **11.473.306** | **8.826.500** | **449.610** | **10.598.787** |

Referência (IBGE/PAM 2025): MT 50,2 Mt de soja e 54,3 Mt de milho; PA 4,4 / 2,7 Mt; TO 5,1 / 2,6 Mt.

### 4.2 Crescimento 2015 → 2025 (OF, IBGE/PAM)

| Sub-região | Soja 2015 → 2025 (Mt) | × | Milho 2015 → 2025 (Mt) | × |
|---|---|---:|---|---:|
| MT-Araguaia Sul | 2,57 → 4,28 | 1,7 | 1,43 → 3,30 | 2,3 |
| MT-Médio Araguaia | 1,30 → 2,30 | 1,8 | 0,58 → 2,14 | 3,7 |
| MT-Norte Araguaia | 0,70 → 2,67 | 3,8 | 0,34 → 1,88 | 5,5 |
| PA-Sul | 0,21 → 1,42 | 6,8 | 0,07 → 0,77 | 11,0 |
| TO (eixo) | 0,48 → 0,80 | 1,7 | 0,35 → 0,74 | 2,1 |

**Leitura:** a fronteira agrícola está migrando para o norte, exatamente onde a BR-158/MT não é pavimentada e onde a saída natural aponta para o Pará e o Tocantins.

### 4.3 Tabela municipal

O arquivo completo, com colunas `MUNICÍPIO | UF | PRODUTO | PRODUÇÃO | ANO | DESTINO POTENCIAL | FONTE`, está em [`data/processed/producao_municipal.csv`](../data/processed/producao_municipal.csv): 222 registros, 46 municípios, 7 produtos. Maiores produtores de soja em 2025: Querência (1.635.100 t), São Félix do Araguaia (1.209.000 t), Canarana (1.137.500 t), Água Boa (819.000 t), São José do Xingu (796.000 t) e Bom Jesus do Araguaia (533.400 t).

O campo **DESTINO POTENCIAL** lista destinos *candidatos* por sub-região (HIP). A rota efetivamente atribuída vem do modelo (§11), nunca da tabela.

### 4.4 Produtos sem base municipal obtida nesta versão

| Produto | Situação | Onde obter |
|---|---|---|
| Carnes (bovina) | Comex municipal mostra exportações de Confresa (34 mil t) e Santana do Araguaia (23 mil t) de carne congelada (OBS, domicílio fiscal) | SIF/MAPA (abate por planta), INDEA-MT e ADEPARÁ (GTA) |
| Bovinos vivos | Efetivo municipal disponível (acima); fluxos não | GTA (INDEA-MT, ADEPARÁ, ADAPEC-TO) |
| Fertilizantes (retorno) | Sem base municipal; só a capacidade da operação COPI→TIPA (1,5 Mt/ano) | ANDA, Comex (importação por URF), VLI |
| Combustíveis | Não levantado | ANP (vendas por município e base de distribuição) |
| Minerais | Não levantado | ANM (AMB e CFEM por município) |
| Produtos florestais | Comex: Redenção exportou 105 mil t de madeira em bruto (OBS, 2025) | IBGE/PEVS, SINAFLOR/IBAMA |

---

## 5. Etapa 3 — Fluxos de carga

### 5.1 Fluxos OBSERVADOS: exportação por UF de origem × porto (Comex Stat 2025, base NCM)

| UF | Produto | Total (Mt) | Principais saídas (participação) |
|---|---|---:|---|
| MT | Soja | 32,06 | Santos 46,0% · Belém 21,9% · Manaus 10,7% · **São Luís 7,2%** · Santarém 7,2% · Paranaguá 2,8% |
| MT | Milho | 22,91 | Santos 39,6% · Belém 28,0% · Santarém 15,4% · Manaus 5,8% · **São Luís 5,8%** |
| PA | Soja | 4,06 | Belém 54,0% · **São Luís 33,9%** · Santarém 8,3% · Santana 2,1% |
| PA | Milho | 0,92 | Santarém 44,5% · Belém 35,7% · **São Luís 10,4%** · Santana 9,0% |
| TO | Soja | 3,92 | **São Luís 92,3%** · Salvador 4,3% · Santos 1,8% |
| TO | Milho | 0,81 | **São Luís 99,0%** |

*Metodologia:* soma de `KG_LIQUIDO` de `EXP_2025.csv` por `SG_UF_NCM` × `CO_URF` (SH4 1201, 1005). *Limitações:* (i) a UF é a de produção declarada, não o município; (ii) a URF é a do despacho, que nem sempre coincide com o porto físico (a "ALF Belém" inclui Vila do Conde/Barcarena); (iii) o registro **não revela a rota interna**. Arquivo: [`comex_exportacao_uf_porto_2025.csv`](../data/processed/comex_exportacao_uf_porto_2025.csv).

### 5.2 Fluxos OBSERVADOS por município: por que não servem de origem física

O Comex municipal registra o **domicílio fiscal da empresa exportadora**, não o local de produção. Razão exportação/produção em 2025 (soja): Redenção **12,96×**, Palmeirante **15,8×**, Porto Nacional 3,2×, Confresa 2,9×. Nesses municípios há sede de trading ou terminal. Em Ribeirão Cascalheira a razão é 0,12×, e em Bom Jesus do Araguaia, 0,18×: a produção é exportada por empresas sediadas em outros municípios. **Conclusão metodológica:** o Comex municipal indica **polos de consolidação** (Redenção, Confresa, Palmeirante), não origens.

### 5.3 Fluxos ESTIMADOS (C0) e POTENCIAIS (C2/C3)

A matriz completa está em [`data/processed/matriz_od.csv`](../data/processed/matriz_od.csv). Divisão por sub-região no C0 (EST):

| Sub-região | Excedente modelado (Mt) | Rodoviário → Barcarena | → TIPA/FNS | → TIPN/FNS | → Rondonópolis/Santos | → Miritituba |
|---|---:|---:|---:|---:|---:|---:|
| MT-Araguaia Sul | 6,59 | 31% | 10% | 14% | 42% | <3% |
| MT-Médio Araguaia | 3,80 | 52% | 16% | 20% | 8% | 4% |
| MT-Norte Araguaia | 3,99 | 57% | 17% | 21% | — | 4% |
| PA-Sul | 1,96 | 65% | 21% | 14% | — | — |
| TO | 1,32 | 16% | 55% | 30% | — | — |

**Como a carga é associada à BR-158 (demonstração metodológica):** para cada par município × cadeia, o caminho de menor custo na rede DNIT é calculado e registrado link a link. O campo `usa_br158` só vale "sim" quando o caminho contém ao menos um link com `Codigo_BR = 158`. O campo `km_na_br158` registra quantos quilômetros do caminho estão na rodovia. No C0, **13,9 Mt/ano** das 17,65 Mt modeladas usam algum trecho da BR-158 (EST). Por esse critério, Canarana e Novo São Joaquim, com destino a Rondonópolis, **não usam** a BR-158/MT ao norte.

**Não foram usadas matrizes O/D do PNL/PNLT:** os arquivos não estavam acessíveis por API nesta etapa (ver §16).

### 5.4 Fluxos OBSERVADOS na ferrovia (ANTT/SIADE, Produção Origem-Destino)

| Fluxo (estação → estação) | 2023 (Mt) | 2024 (Mt) | 2025 (Mt) |
|---|---:|---:|---:|
| Palmeirante → Ponta da Madeira: soja | 2,37 | 4,04 | 3,08 |
| Palmeirante → Ponta da Madeira: milho | 2,07 | 1,83 | 1,71 |
| Ponta da Madeira → Palmeirante: fertilizantes (KCl, fosfato, adubos) e combustível | 0,39 | 0,35 | 0,56 |
| Porto Nacional → Ponta da Madeira: soja + milho | — | 4,89 | 3,88 |
| Porto Franco → Ponta da Madeira: soja + milho | — | 3,07 | 2,29 |
| **FNS tramo norte, todas as cargas** | **13,57** | **17,50** | **14,00** |

*Metodologia:* soma de `TU` dos registros com `Ferrovia = FNSTN` (os fluxos seguem pela EFC até Ponta da Madeira; os registros da EFC não foram somados, para não contar em dobro). Cada par O/D foi roteado pelo caminho mínimo na rede EPL, gerando a carga observada por trecho e por ano (`obs_{ano}_t` em `rede_ferroviaria.geojson`).
*Limitação:* a origem é a **estação**, não o município produtor. O dado não diz quanto da carga de Palmeirante vem do Vale do Araguaia.
Série mensal: [`ferrovia_observada_estacoes_mensal.csv`](../data/processed/ferrovia_observada_estacoes_mensal.csv). Em 2024, a saída de Palmeirante teve pico em março (1,07 Mt) e mínimo em jan/dez (~0,14 Mt).

---

## 6. Etapa 4 — Tráfego rodoviário

### 6.1 Dados DNIT disponíveis

Fonte principal: **DNIT, PNCT 2023** (geoserviço público `vw_pnct_202301b`, VMDa por link e sentido).

| Item | Situação | Classe |
|---|---|---|
| VMDa BR-158/MT pavimentada | 1.225 – 2.383 veíc./dia. Crescente > decrescente no norte (ex.: 158BMT0182, Confresa: 944 × 504) | OF |
| VMDa BR-158/PA | 1.264 – 1.680 veíc./dia | OF |
| Trechos não pavimentados da BR-158/MT (158BMT0205/0207/0210/0215, 125,5 km no SNV 202607A) e contorno (158CMT1005–1020, 184,8 km) | **Sem VMDa na fonte** | lacuna |
| Classificação veicular por sentido (classes A–J) | Não disponível no geoserviço público | lacuna (pedir ao DNIT) |
| Sazonalidade mensal | Não consta no PNCT | lacuna |
| "~2 mil carretas/dia" no trecho | Estimativa do DNIT citada em comunicado oficial (21/05/2026) | OF (sem metodologia publicada) |

### 6.2 Tráfego × carga estimada

Nos trechos pavimentados da BR-158/MT ao norte (158BMT0170 a 0200) e na BR-158/PA, o modelo C0 atribui **6,8 a 10,8 Mt/ano de grãos** (EST). Com as hipóteses adotadas, isso equivale a:

- **500 a 800 caminhões carregados por dia** em média anual (37 t/viagem);
- **1.000 a 1.600 caminhões/dia no pico de safra** (50% do volume em 90 dias), só no sentido carregado.

Comparação com os dados oficiais:

- o VMDa do DNIT (PNCT 2023, todas as categorias, média anual) nos mesmos trechos é de **1.225 a 1.680 veíc./dia**. O sentido crescente, rumo ao norte, é quase o dobro do decrescente, coerente com o escoamento de grãos para o norte;
- a média anual de ida + volta modelada (1.000 a 1.600) está **na mesma ordem de grandeza** do VMDa oficial e da menção do DNIT a ~2 mil carretas/dia.

O pico sazonal modelado supera o VMDa médio anual, o que é esperado. É um **indicativo de saturação sazonal**, não de capacidade anual insuficiente. Arquivo: [`br158_trafego_vs_carga.csv`](../data/processed/br158_trafego_vs_carga.csv).

*Limitação:* não há contagem classificada que permita separar caminhões de grãos, gado, insumos e veículos leves. A comparação serve para **validar a ordem de grandeza**, não para calibrar o modelo.

---

## 7. Etapa 5 — Ferrovia Norte-Sul

| Atributo | Valor | Fonte / ano | Classe |
|---|---|---|---|
| Extensão total (Açailândia/MA – Estrela d'Oeste/SP) | ~2,2 mil km | Imprensa, 2023 (conclusão das obras em 25/05/2023) | OF-secundária |
| Tramo norte (Açailândia–Porto Nacional) | Subconcessão VLI | ANTT / imprensa | OF |
| Tramo central (Porto Nacional–Estrela d'Oeste) | Rumo Malha Central, 1.537 km | Imprensa | OF-secundária |
| Conexão com o porto | Açailândia → EFC (Vale) → Ponta da Madeira / Itaqui | DNIT/EPL | OF |
| Palmeirante no tronco da FNSTN | km 451 a partir de Açailândia (tronco de 722,5 km) | ANTT, Declaração de Rede 2025 | OF |
| Distância Palmeirante → Itaqui na rede EPL | 973 km | Este estudo | EST |
| **Carga observada FNSTN** | 13,57 / 17,50 / 14,00 Mt (2023/24/25) | ANTT/SIADE | **OBS** |
| **Saída de grãos de Palmeirante** | 4,44 / 5,87 / 4,79 Mt | ANTT/SIADE | **OBS** |
| Capacidade de carregamento do TIPA | 20.000 t/dia | ANTT DR 2025 | OF |
| Trecho mais restrito | Fazenda Maravilha–Porto Franco: 1,64 trem/dia ocioso por sentido (≈4,4 Mt/ano com trem de 7.520 t e 360 dias, EST) | ANTT DR 2025 | OF / EST |
| Volume FNS (VLI) 2022 | ~15 Mt (2021: 12,7 Mt) | Imprensa (VLI) | OF-secundária |
| Corredor Norte VLI 2025 | ~15 bilhões de TKU (+4,1% sobre 2024), recorde | Agência iNFRA, 14/04/2026 | OF-secundária |
| VLI, grãos e farelo em todas as ferrovias, 2025 | 23 Mt úteis (+16%) | Revista Cultivar / AgFeed, 2026 | OF-secundária |
| Principais cargas | Soja, milho, farelo (exportação); fertilizantes e combustíveis (retorno) | VLI | OF |
| Terminais no tramo norte | TIPA (Palmeirante), TIPN (Porto Nacional); pátio de Açailândia | VLI | OF (lista parcial) |

**Cargas da área de influência da BR-158 com potencial de usar a FNS:** soja e milho de MT-Norte Araguaia, MT-Médio Araguaia e PA-Sul, com excedente modelado de 9,75 Mt/ano. No retorno, fertilizantes (via COPI/TIPA). Algodão, carne e gado dependem de contêiner ou vagão frigorífico e de estrutura de terminal que **não foi identificada** no TIPA (lacuna).

---

## 8. Etapa 6 — Portos e destinos (comparação de cadeias, C0 × C2)

Exemplo para o maior produtor da área, **Querência/MT** (EST/CEN; custo = frete + transbordo, sem custos portuários):

| Cadeia | Rodo C0 / C2 (km) | Outro modo (km) | Tempo C0 / C2 (h)¹ | Custo C0 (R$/t) | Custo C2 (R$/t) | Participação C0 → C2 |
|---|---:|---:|---:|---:|---:|---:|
| Rodoviário direto → Barcarena | 1.608 / 1.672 | 0 | 25,0 / 24,6 | 287,3 | 285,5 | 47,7% → 40,3% |
| Rodo → TIPA Palmeirante + FNS/EFC → Itaqui | 1.030 / 1.118 | 973 | 84,1 / 79,1 | 322,0 | **295,4** | 14,2% → **28,5%** |
| Rodo → TIPN Porto Nacional + FNS/EFC → Itaqui | 925 / 990 | 1.244 | 90,9 / 90,4 | 315,3 | 313,5 | 17,9% → 15,2% |
| Rodo → Rondonópolis + ferrovia → Santos | 920 / 920 | 1.622² | 101,8 | 316,3 | 316,3 | 17,3% → 13,7% |
| Rodo → Miritituba + hidrovia → Barcarena | 1.439 / 1.439 | 1.113² | 167,3 | 368,0 | 367,4 | 2,8% → 2,3% |

¹ Tempo de deslocamento nas velocidades PNCT, mais 24 h por transbordo; não inclui fila, descanso nem espera no porto.
² Distância geodésica × circuidade (HIP): não há geometria desses trechos na base usada.

**Leitura:** com os parâmetros adotados, o rodoviário direto até Barcarena é competitivo para o Araguaia mato-grossense. Isso é coerente com os 22% da soja de MT exportada pela URF Belém (OBS). No C2, o custo pelo TIPA cai R$ 26,6/t e ele passa a ser a cadeia ferroviária mais barata para Querência. A distância rodoviária até o TIPA *aumenta* (1.030 → 1.118 km) porque o caminho troca estradas de terra e balsa por rodovias pavimentadas mais longas, incluindo o contorno da TI.

---

## 9. Etapa 7 — Terras Indígenas e restrições territoriais

### 9.1 TIs a menos de 15 km das rodovias do eixo (FUNAI, 2026; distâncias = EST)

| TI | Povo | Situação | Relação com o eixo |
|---|---|---|---|
| **Marãiwatsédé** | Xavante | Regularizada, 165.241 ha | Traçado atual da BR-158/MT **dentro da TI (~44,6 km)**; BR-242/MT com ~9,2 km dentro. Contorno oficial a 3–5 km a leste. |
| **Pimentel Barbosa** | Xavante | Regularizada, 328.966 ha | BR-158/MT pavimentada corre **junto ao limite** (0,02–0,3 km) por ~62 km. |
| Urubu Branco | Tapirapé | Regularizada | ~4,5 km da BR-158/MT |
| Krenrehé | Krenák | Regularizada (reserva) | ~11 km da BR-158/MT |
| Las Casas | Kayapó | Regularizada | ~5 km da BR-155/PA; ~12 km da PA-287 |
| Kraolândia | Krahô | Regularizada | ~7 km da TO-226 (acesso ao TIPA) |
| Parque do Araguaia | Tapirapé, Javaé, Karajá, Avá-Canoeiro | Regularizada | < 1 km das BR-242 MT/TO |
| Taego Ãwa | Avá-Canoeiro | Declarada | ~6 km da BR-242/TO |

Fora da faixa de 15 km do eixo, estradas estaduais alimentadoras com carga modelada cruzam outras TIs: MT-430 na **TI Kapôt Nhinore** (Kayapó, *delimitada*, processo em curso), MT-322 na TI Capoto/Jarina e acessos junto ao Parque do Xingu (ver `criticidade_links.csv`). Além delas, outras 28 TIs aparecem no recorte do estudo (camada `terras_indigenas.geojson`). Localizações de aldeias **não foram incluídas**: publicá-las exige avaliação com a FUNAI e as comunidades.

### 9.2 Matriz Infraestrutura × Território × Ambiente × Logística

| Trecho | Infraestrutura | Território | Ambiente | Logística |
|---|---|---|---|---|
| BR-158/MT na TI Marãiwatsédé (atual) | ~107 km sem pavimento; sem VMDa oficial | Tráfego pesado atravessa terra Xavante regularizada; histórico de conflito fundiário e desintrusão | Poeira, atropelamento de fauna, acesso a corpos d'água | Única ligação direta atual Norte↔Sul do Araguaia-MT |
| Contorno 195,42 km (C1) | Pavimento novo; +64 km no eixo | Retira o tráfego de dentro da TI; exige definir com a comunidade o uso do leito antigo | Licença do Ibama com condicionantes: passagens de fauna, acesso das populações a corpos d'água, recuperação de áreas degradadas | Confiabilidade o ano todo; custo por tonelada praticamente igual ao atual no modelo |
| BR-158/MT ao longo da TI Pimentel Barbosa | Pavimentada | Faixa de domínio no limite da TI | Pressão de borda | Tronco do Araguaia Sul |
| PA-287 + travessia do Araguaia (C2) | 53 km sem pavimento; natureza da travessia a confirmar | TI Las Casas a ~12 km | Travessia sobre o Araguaia (APP, ictiofauna, regime de cheia) | Destrava o TIPA para PA-Sul e MT-Norte |
| TO-335 / TO-226 → TIPA | Pavimentada; restauração em curso (Ageto) | TI Kraolândia a ~7 km | — | Até 900 bitrens/dia na safra, segundo o governo do TO (OF-secundária) |

### 9.3 Licenciamento e condicionantes conhecidos

- BR-158/MT, contorno: licença do Ibama para 86 km do Lote A (jan/2025). Condicionantes: passagens de fauna, acesso das populações locais a corpos d'água e recuperação de áreas degradadas (OF, via Poder360/Agência Gov).
- Anuência da FUNAI para o novo traçado (OF-secundária, O Eco). Termo e condicionantes do componente indígena **não obtidos** (lacuna).
- PA-287/TO-335/travessia: **não foi identificado processo de licenciamento** para a ponte (lacuna).

---

## 10. Etapa 8 — Gargalos e índice de criticidade

### 10.1 Metodologia do índice

O índice é calculado para cada link com carga modelada (arquivo [`criticidade_links.csv`](../data/processed/criticidade_links.csv)). É a **média simples** dos componentes disponíveis, cada um normalizado entre 0 e 1:

| Componente | Regra | Fonte |
|---|---|---|
| Pavimento | 1 = não pavimentado; 0 = pavimentado | DNIT SNV 202607A (federais); PNCT 2023 (estaduais) |
| Travessia | 1 = link do tipo travessia (balsa ou a confirmar) | PNCT 2023 |
| Carga | carga C0 do link ÷ maior carga C0 da rede | Modelo (EST) |
| VMDa | VMDa ÷ maior VMDa do eixo (omitido quando não há) | DNIT PNCT 2023 |
| Interferência com TI | 1 = intersecta; 0,5 = a até ~10 km; 0 = demais | FUNAI |
| Interferência com UC | 1 = intersecta | ICMBio |
| Velocidade | 1 − velocidade/80 | PNCT 2023 |

Pesos iguais (HIP). O índice **ordena prioridades de análise**; não mede risco nem justifica investimento sozinho.

### 10.2 Gargalos priorizados

| # | Gargalo | Evidência | Classe |
|---|---|---|---|
| 1 | BR-158/MT dentro da TI Marãiwatsédé (links R13838, R13582) | Índices mais altos da rede (0,49 e 0,48): sem pavimento, alta carga, dentro da TI | EST |
| 2 | 125,5 km sem pavimento no traçado atual da BR-158/MT (12,0 em obras) e contorno de 184,8 km com 75,9 km em obras e 107,5 km só planejados | DNIT SNV 202607A | OF |
| 3 | Travessia do Araguaia Conceição–Couto Magalhães (PA-447/TO-336) | Sem pavimento, 30 km/h; natureza ponte/balsa não identificada | OF / lacuna |
| 4 | Travessia por balsa no caminho mínimo atual (link PNCT 29653290, ~8 km, ~50,0° O; 9,24° S) | O modelo C0 envia 4,1 Mt/ano por ela (alocação sem restrição de capacidade). Na prática, a capacidade de balsa limita esse fluxo | EST |
| 5 | Capacidade ferroviária | Terminal (20.000 t/dia) comporta o C2. O limite está na linha: o trecho Fazenda Maravilha–Porto Franco tem 1,64 trem/dia ocioso por sentido (≈4,4 Mt/ano) | OF / EST |
| 6 | Estradas estaduais sem pavimento no MT (ex.: MT-322, MT-424 e acessos na borda de TIs) | Índices de 0,45 a 0,47 | EST |
| 7 | Ausência de contagem classificada na BR-158/MT | Sem classes veiculares na fonte pública; trechos sem pavimento sem VMDa | OF / lacuna |
| 8 | Sazonalidade | Pico modelado (ida + volta) > VMDa anual nos links do norte | EST |
| 9 | Distância até a ferrovia | Querência → TIPA: 1.118 km rodoviários no C2 | EST |
| 10 | Custo de transbordo e fila nos terminais | Sem dado observado (parâmetro HIP de R$ 22/t) | lacuna |

---

## 11. Etapa 9 — Cenários

### 11.1 Definição

| Cenário | Intervenções na rede / custos | Base |
|---|---|---|
| **C0** Situação atual | Rede de simulação como está (superfície federal pelo SNV 202607A; trechos em obras contam como não pavimentados) | OF + parâmetros HIP |
| **C1** BR-158/MT pavimentada | + contorno TI (lotes A e B, geometria DNIT); traçado na TI removido da rede (HIP); 7 links não pavimentados da BR-158/MT pavimentados (196 km) | CEN |
| **C2** C1 + PA-287/TO-335 + FNS | + PA-287 pavimentada (53 km); travessia do Araguaia como ponte pavimentada (18 km) | CEN |
| **C3** Redistribuição multimodal | C2 + tarifa ferroviária −15%, transbordo −25%, carregamento de grãos em Marabá/EFC (potencial) | CEN |

### 11.2 Resultados (carga modelada: 17,65 Mt/ano de soja + milho, fixa entre cenários)

| Indicador | C0 | C1 | C2 | C3 |
|---|---:|---:|---:|---:|
| Participação rodoferroviária | 53,1% | 52,8% | 60,7% | 80,8% |
| Participação rodoviária pura | 43,9% | 44,1% | 36,7% | 18,0% |
| Carga via TIPA Palmeirante (Mt/ano) | 3,06 | 3,06 | **5,17** | 4,76 |
| Carga destinada a Itaqui (Mt/ano) | 6,24 | 6,24 | 7,91 | **11,44** |
| Carga que usa a BR-158 (Mt/ano) | 13,88 | 13,88 | 14,14 | 14,29 |
| Custo médio ponderado (R$/t) | 257,1 | 257,1 | 254,0 | 240,4 |
| Distância rodoviária média (km) | 992 | 1.016 | 986 | 902 |
| t·km rodoviárias (bilhões/ano) | 17,5 | 17,9 | 17,4 | 15,9 |
| Eixo R. Cascalheira → TIPA (km rodoviários) | 936³ | 1.000 | 1.024 | 1.024 |
| *Referência observada (ANTT 2025): saída de grãos de Palmeirante* | *4,79* | — | — | — |

³ No C0, o caminho mínimo evita Redenção: segue 126 km pela BR-158/PA, cruza o Araguaia por balsa (PNCT) e usa estradas estaduais do TO até a TO-335.

**Interpretação:**

- **C1 isolado não muda a divisão modal.** O contorno encarece a distância na mesma proporção em que o pavimento barateia o km. Os benefícios reais do C1 (trafegabilidade na chuva, menos avarias, menos acidentes, menos tempo de viagem na estação chuvosa e retirada do tráfego da TI) **não entram no custo por tonelada** do modelo. Para capturá-los, seria preciso modelar a indisponibilidade sazonal dos trechos não pavimentados (dado não disponível).
- **C2 é o cenário que reorganiza o território:** o TIPA passa a ser a cadeia ferroviária dominante para o PA-Sul (37%), o MT-Norte (33%) e o MT-Médio Araguaia (30%). O acréscimo no terminal (+2,1 Mt/ano) cabe na capacidade ociosa do trecho mais restrito da FNS (~4,4 Mt/ano, EST).
- **C3 mostra que a competitividade ferroviária depende mais de tarifa, transbordo e capacidade do que de rodovia.** Uma alternativa por Marabá/EFC, sem terminal de grãos confirmado, capturaria 26–30% das sub-regiões do norte. É uma hipótese a investigar com a Vale e a ANTT.

**Volumes de veículos:** as viagens carregadas somam ~477 mil/ano em todos os cenários, porque todas as cadeias têm uma perna rodoviária. O que muda é a **distância rodoviária** (t·km −9% no C3). Por link, os caminhões/dia de pico estão em `rede_rodoviaria.geojson`.

**Não calculados por falta de dados:** capacidade viária (HCM) por link, emissões e acidentes.

---

## 12. Etapa 10 — Matriz O/D simplificada

Arquivo: [`data/processed/matriz_od.csv`](../data/processed/matriz_od.csv), com colunas `cenario, origem, destino, alternativa, produto, toneladas, participacao_pct, modal_atual_ou_potencial, dist_rod_km, dist_outro_modo_km, dist_total_km, km_na_br158, tempo_h, custo_r_t, caminhoes_ano, usa_br158, classificacao`.

**Principais pares no C0 (EST):**

| Origem | Cadeia | Mt/ano | Rodo (km) | km na BR-158 | R$/t |
|---|---|---:|---:|---:|---:|
| Querência/MT | Rodo → Barcarena | 1,40 | 1.608 | 692 | 287 |
| São Félix do Araguaia/MT | Rodo → Barcarena | 1,11 | 1.474 | 569 | 265 |
| Canarana/MT | Rodo → Rondonópolis → Santos | 0,92 | 557 | 0 | 280 |
| São José do Xingu/MT | Rodo → Barcarena | 0,65 | 1.391 | 442 | 244 |
| Água Boa/MT | Rodo → Rondonópolis → Santos | 0,59 | 665 | 232 | 273 |
| Querência/MT | Rodo → TIPN → Itaqui | 0,53 | 925 | 518 | 315 |
| Querência/MT | Rodo → Rondonópolis → Santos | 0,51 | 920 | 401 | 316 |
| Novo São Joaquim/MT | Rodo → Rondonópolis → Santos | 0,50 | 293 | 0 | 220 |

**No C2 surgem novos pares:** Querência → TIPA → Itaqui (0,75 Mt) e São Félix do Araguaia → TIPA → Itaqui (0,57 Mt).

---

## 13. Etapa 11 — WebGIS

A especificação completa está em [`docs/especificacao_webgis.md`](especificacao_webgis.md). Há um protótipo funcional em [`webgis/index.html`](../webgis/index.html), com camadas, cenário, produto, modal, ano, espessura proporcional ao fluxo, sentido do fluxo e painel lateral de 14 itens.

Na v1.1, o mapa ganhou:
- **fluxo ferroviário observado da ANTT**, com seletor de ano 2023–2025;
- estações ferroviárias com entradas e saídas observadas;
- capacidade oficial por trecho no painel;
- camada de **tráfego VMDa do DNIT** no lugar dos postos PNCT.

Na v1.2, essa camada passou a ser **"Malha federal SNV 202607A + VMDa DNIT"**: todos os trechos federais vigentes (inclusive os sem contagem), com tracejado para não pavimentados ou em obras e pontilhado para planejados.

---

## 14. Validação e limitações

| Teste | Resultado | Implicação |
|---|---|---|
| Ordem de grandeza do tráfego na BR-158/MT | Caminhões de ida + volta em média anual (1.000–1.600) comparáveis ao VMDa DNIT (1.225–1.680) e aos ~2 mil carretas/dia citados pelo DNIT | Geração e alocação plausíveis |
| **Ferrovia: modelo × observado** | No trecho Gavião–Palmeirante, o modelo C0 atribui **6,24 Mt/ano** só à área de estudo. O observado de Palmeirante + Porto Nacional (soja + milho, 2025) soma **8,67 Mt**, e esses terminais também recebem carga do TO, GO e MA | O modelo provavelmente **superestima** a participação ferroviária do Araguaia. Calibrar com a origem municipal da carga nos terminais (VLI) |
| Palmeirante | C0 modelado de 3,06 Mt da área < 4,79 Mt observados na estação (2025) | Coerente, mas não calibrável sem a origem da carga |
| Divisão por porto | O modelo usa grupos de destino; o Comex só existe por UF | Sem calibração: parâmetro THETA e custos são HIP |
| Distância Redenção–Palmeirante | 242 km até o terminal / 287 km até a sede × ~303 km citados | O número citado não tem documento oficial |

**Limitações estruturais:**

- alocação sem restrição de capacidade (sem congestionamento, fila ou limite de balsa e terminal);
- demanda fixa (sem elasticidade da produção à infraestrutura);
- só soja e milho;
- sem sazonalidade explícita;
- custos portuários ignorados;
- geometria da rede de simulação do PNCT 2023 e tráfego do PNCT 2023, ambos anteriores às obras de 2024–2026; a superfície federal já segue o SNV 202607A, mas o VMDa dos trechos que mudaram não foi recontado;
- tempos sem descanso obrigatório.

---

## 15. Resposta à pergunta central

- **Quais cargas:** soja e milho (≈17,7 Mt/ano de excedente na área, EST sobre OF). No retorno, fertilizantes. Carne, gado e algodão são potenciais secundários, sem base de fluxo.
- **De onde vêm:** Querência, São Félix do Araguaia, Canarana, São José do Xingu, Água Boa, Bom Jesus do Araguaia, Confresa, Santa Cruz do Xingu (MT), Santana do Araguaia e Santa Maria das Barreiras (PA). O crescimento mais rápido está no **Norte Araguaia e no sul do Pará**.
- **Para onde vão hoje:**
  - Mato Grosso exporta majoritariamente por Santos e pelo Arco Norte (Belém/Barcarena, Manaus, Santarém). Só ~7% sai por Itaqui (OBS, por UF);
  - o Tocantins já é "da FNS" (92–99% por Itaqui).
- **Por quais modais:** a primeira perna é sempre rodoviária; ela é longa (média de ~1.000 km, EST) e passa pela BR-158 para ~79% da carga modelada.
- **O que limita:**
  1. BR-158/MT sem pavimento e dentro da TI Marãiwatsédé;
  2. travessia do Araguaia e PA-287 incompletas;
  3. capacidade do TIPA e da FNS diante da nova demanda;
  4. tarifa e transbordo ferroviários;
  5. ausência de dados de tráfego e O/D para dimensionar tudo isso.
- **Como a infraestrutura muda o território:**
  - a pavimentação com contorno (C1) dá **confiabilidade**, mas não muda a geografia dos destinos;
  - a integração Redenção → Palmeirante (C2) **reorienta parte do Araguaia para a FNS/Itaqui**;
  - a competitividade ferroviária (C3) define **quanto** dessa carga migra.
  - A carga e o risco se concentram nas bordas de TIs Xavante, Tapirapé e Kayapó. Por isso, **governança territorial e consulta indígena são parte do projeto, não uma etapa posterior.**

---

## 16. Dados a obter para evoluir para um modelo de demanda robusto

| Órgão | Dado | Uso no modelo |
|---|---|---|
| **DNIT** | Contagens **classificadas por categoria veicular e sentido**; versão mais recente da contagem; metodologia (contagem × expansão) por trecho; contagem nos trechos não pavimentados da BR-158/MT; boletins de medição dos lotes A e B (confirmar os "~30 km"); projeto executivo do contorno | Separar caminhões de grãos do tráfego total; cronograma do C1 |
| **DNIT/IBAMA/FUNAI** | Licenças (LP/LI), PBA e componente indígena (PBAI) do contorno; condicionantes; estudo de impacto sobre as TIs Marãiwatsédé e Pimentel Barbosa | Restrições e custos socioambientais |
| **Ministério dos Transportes / Infra S.A.** | Matrizes O/D de cargas do PNL 2035/2050 (zonas, produtos, modos); rede de simulação do PNL; estudos de viabilidade da ligação Redenção–Palmeirante e da ponte sobre o Araguaia | Substituir a geração/distribuição hipotética |
| **ANTT** | Tarifas praticadas e tarifas-teto da FNS/EFC; Declaração de Rede da EFC. *Já obtidos na v1.1: Produção Origem-Destino 2023–2025 (SIADE) e Declaração de Rede FNSTN 2024–2025* | Custo ferroviário |
| **VLI** | Origem (município) da carga recebida no TIPA e no TIPN; capacidade de recepção e expedição; tempos de fila; plano de expansão; fluxo de fertilizantes COPI→TIPA | Calibração da escolha modal |
| **Vale** | Viabilidade de carregamento de grãos em Marabá/EFC | Validar a alternativa C3 |
| **SEINFRA-MT, SETRAN-PA, AGETO-TO** | Situação e contagens da PA-287, TO-335/TO-226, PA-447/TO-336; confirmar ponte ou balsa em Conceição–Couto Magalhães; projetos de pavimentação | Rede estadual e C2 |
| **EMAP (Itaqui), CDP (Barcarena/Santarém), ANTAQ** | Movimentação por terminal, produto e origem declarada; filas de navios; capacidade | Destinos e restrições portuárias |
| **ESALQ-LOG (SIFRECA), CONAB** | Fretes rodoviários observados por rota (R$/t) na safra | Calibrar CUSTO_ROD_PAV e FATOR_NAO_PAV |
| **MAPA/SIF, INDEA-MT, ADEPARÁ, ADAPEC-TO** | GTA (origem-destino de bovinos); abate por frigorífico | Fluxos de carne e gado |
| **ANM, ANP** | Produção mineral por município; vendas de combustíveis por base | Cargas gerais e retorno |
| **Operadores logísticos / tradings** | Pesquisa O/D embarcada (entrevistas em postos fiscais, balanças, armazéns) | Matriz O/D observada |

---

## 17. Fontes

| Fonte | Ano | Indicador | Valor (exemplo) | Metodologia | Limitação |
|---|---|---|---|---|---|
| IBGE / PAM, tabela 1612 (API SIDRA) | 2015–2025 | Produção e área colhida por município | Querência: 1.635.100 t de soja (2025) | Levantamento municipal anual | Estimativa declaratória; não informa destino |
| IBGE / PPM, tabela 3939 | 2025 | Efetivo bovino | PA-Sul: 4,29 milhões de cabeças | Levantamento anual | Estoque, não fluxo |
| IBGE / Malhas municipais (API v3) | 2024/25 | Polígonos e centróides das zonas | 46 zonas | — | Centróide ≠ sede urbana |
| MDIC / Comex Stat (`EXP_2025.csv`, API /cities) | 2025 | Exportação por UF × URF e por município | MT soja via São Luís: 7,2% | Registros de exportação | URF ≠ porto físico; município = domicílio fiscal |
| **DNIT — SNV 202607A** (shapefile `SNV_202607A`, SIRGAS 2000) | jul/2026 | Malha federal vigente: geometria, superfície, obras, coincidências | 1.085 trechos na área; BR-158/MT: 87,9 km em obras de pavimentação | Cadastro oficial do DNIT | "Em obras" indica obra registrada, não extensão concluída; geometria simplificada (~55 m) |
| DNIT — SNV 202301B (geoserviço `vw_snv_rod`, filtro `Versao_SNV`) | 2023 | Geometria da versão anterior (comparação com o SNV 202607A) | 812 trechos na área | Junção por código SNV | Geometria simplificada (~55 m) |
| **DNIT / PNCT 2023** (`vw_pnct_202301b`) | 2023 | Geometria/topologia da rede de simulação (inclui estaduais e conectores) e **VMDa por sentido** | 4.400 links; BR-158/MT 158BMT0182: 944 + 504 veíc./dia | Geoserviço público do DNIT | Sem classes veiculares; links sem pavimento sem VMDa |
| **ANTT/SIADE — Produção Origem-Destino** | 2023–2025 | TU e TKU mensais por estação O/D | Palmeirante → Ponta da Madeira: 4,79 Mt (2025) | Declaração das concessionárias à ANTT | Origem = estação, não município |
| **ANTT — Declaração de Rede FNSTN** | 2024, 2025 | Pátios (km), capacidade por trecho, terminais, trem-tipo | TIPA 20.000 t/dia; Palmeirante km 451 | Declaração anual da concessionária | Capacidade teórica |
| DNIT/EPL — `vw_epl_terminais`, `vw_epl_patios` | — | Coordenadas oficiais de terminais e pátios | TIPA (-48,228; -8,073) | Cadastro | — |
| DNIT / Obras Diretas (`OBRAS_DIRETAS`) | 2026 | Lotes, contratos, extensões e geometria do contorno | 93,99 + 101,43 km | Cadastro de obras | Datas de término desatualizadas |
| DNIT / EPL ferrovias (`vw_epl_ferrovias`) | — | Geometria FNS/EFC/FTL | TIPA → Itaqui: 937 km | — | Descontinuidades topológicas |
| ANTAQ (via geoserviço DNIT) | — | Portos e ETCs | Itaqui, Santarém, Miritituba | — | Coordenadas pontuais |
| FUNAI / GeoServer `tis_poligonais` | 2026 | Limites, fase e povos das TIs | Marãiwatsédé: 165.241 ha, regularizada | — | Sem aldeias (adequado) |
| ICMBio (via geoserviço DNIT) | — | Unidades de conservação | 53 UCs no recorte | — | Cobertura de UCs estaduais a verificar |
| VLI, infográfico Complexo TIPA | 2025 | Movimentação e armazenagem do TIPA | 4,3 Mt (2024) | Dado do operador | Sem abertura por origem |
| DNIT / Agência Gov | 21/05/2026 | 12 km entregues; ~2 mil carretas/dia | — | Comunicado oficial | Metodologia das carretas não publicada |
| Poder360 | 20/01/2025 | Licença Ibama, 86 km; lotes; condicionantes | — | Jornalismo | Fonte secundária |
| Agência iNFRA; Revista Cultivar; AgFeed | 2026 | Volumes da VLI e do Itaqui | 15 bi TKU; 20,14 Mt | Jornalismo (dados das empresas) | Fonte secundária |
| Governo do Tocantins (to.gov.br) | 2022–2025 | TO-335: restauração; até 900 bitrens/dia na safra | — | Comunicado oficial | Sem contagem publicada |
| O Liberal | — | PA-287: 189 km, >155 km pavimentados | — | Jornalismo | Diverge da rede de simulação (148 km, 53 sem pavimento) |
| Monitor Mercantil | 2023 | FNS: 15 Mt em 2022 | — | Jornalismo (dado VLI) | Fonte secundária |

Registro completo por dado: [`docs/fontes.csv`](fontes.csv).
