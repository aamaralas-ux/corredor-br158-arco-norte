"""Parâmetros do modelo de demanda/escolha.

TODOS os valores abaixo são HIPÓTESES DE TRABALHO (classificação: HIPÓTESE), exceto
onde indicado. Não são dados observados. Devem ser substituídos por valores calibrados
(fretes SIFRECA/ESALQ-LOG, tarifas ANTT/contratos, pesquisas O/D) antes de qualquer uso
decisório. Ver docs/relatorio.md §Metodologia e data/processed/parametros_modelo.csv.
"""

# --- Custos unitários (R$/t) -------------------------------------------------
# Ordem de grandeza compatível com fretes de grãos de longa distância praticados no
# Centro-Norte; valores NÃO calibrados.
CUSTO_ROD_PAV = 0.17        # R$/t·km, rodovia pavimentada
FATOR_NAO_PAV = 1.6         # multiplicador de custo em rodovia não pavimentada
CUSTO_FERRO = 0.085         # R$/t·km, ferrovia (tarifa+frete)
CUSTO_HIDRO = 0.05          # R$/t·km, hidrovia (comboio)
CUSTO_TRANSBORDO = 22.0     # R$/t por transbordo (rodo→ferro, rodo→hidro)
CUSTO_BALSA = 12.0          # R$/t, penalidade por travessia de balsa (link 'Travessia')

# --- Velocidades (km/h) -------------------------------------------------------
VEL_CONECTOR = 40           # conectores PNCT (Velocidade_Via=999)
VEL_NOVA_PAV = 80           # trechos pavimentados nos cenários
VEL_FERRO = 25              # velocidade comercial média trem de grãos
VEL_HIDRO = 10              # comboio fluvial
TEMPO_TRANSBORDO_H = 24     # espera/transbordo por terminal

# --- Circuidade para trechos sem geometria na base -----------------------------
CIRC_HIDRO = 1.30           # Miritituba→Barcarena (hidrovia Tapajós/Amazonas)
CIRC_FERRO_SUL = 1.35       # Rondonópolis→Santos (Rumo Malha Norte/Paulista)

# --- Geração de carga -----------------------------------------------------------
EXCEDENTE = {               # fração da produção municipal que sai do município
    "Soja (em grão)": 1.00,
    "Milho (em grão)": 0.70,
}
PAYLOAD_T = 37.0            # t líquidas por viagem (bitrem 7 eixos)
FRACAO_PICO = 0.50          # fração do volume anual escoada nos 90 dias de pico
DIAS_PICO = 90

# --- Escolha modal (logit multinomial) ------------------------------------------
THETA = 0.035               # sensibilidade ao custo generalizado (1/(R$/t))

# --- Cenário 3 -------------------------------------------------------------------
C3_DESCONTO_FERRO = 0.15    # redução tarifária ferroviária (ganho de escala/concorrência)
C3_DESCONTO_TRANSBORDO = 0.25

PARAM_DOC = [
    ("CUSTO_ROD_PAV", CUSTO_ROD_PAV, "R$/t·km", "Frete rodoviário de grãos, pavimento"),
    ("FATOR_NAO_PAV", FATOR_NAO_PAV, "-", "Multiplicador de custo em leito natural/cascalho"),
    ("CUSTO_FERRO", CUSTO_FERRO, "R$/t·km", "Frete ferroviário de grãos"),
    ("CUSTO_HIDRO", CUSTO_HIDRO, "R$/t·km", "Frete hidroviário"),
    ("CUSTO_TRANSBORDO", CUSTO_TRANSBORDO, "R$/t", "Transbordo em terminal"),
    ("CUSTO_BALSA", CUSTO_BALSA, "R$/t", "Travessia por balsa"),
    ("VEL_FERRO", VEL_FERRO, "km/h", "Velocidade comercial ferroviária"),
    ("VEL_HIDRO", VEL_HIDRO, "km/h", "Velocidade comboio"),
    ("CIRC_HIDRO", CIRC_HIDRO, "-", "Circuidade hidroviária (sem geometria na base)"),
    ("CIRC_FERRO_SUL", CIRC_FERRO_SUL, "-", "Circuidade ferroviária Rondonópolis–Santos"),
    ("EXCEDENTE_SOJA", EXCEDENTE["Soja (em grão)"], "-", "Fração da produção que deixa o município"),
    ("EXCEDENTE_MILHO", EXCEDENTE["Milho (em grão)"], "-", "Fração da produção que deixa o município"),
    ("PAYLOAD_T", PAYLOAD_T, "t/viagem", "Carga útil média por caminhão"),
    ("FRACAO_PICO", FRACAO_PICO, "-", "Fração anual concentrada no pico de safra"),
    ("DIAS_PICO", DIAS_PICO, "dias", "Duração do pico"),
    ("THETA", THETA, "1/(R$/t)", "Parâmetro logit de escolha de rota/modo"),
    ("C3_DESCONTO_FERRO", C3_DESCONTO_FERRO, "-", "Redução tarifária ferroviária no C3"),
    ("C3_DESCONTO_TRANSBORDO", C3_DESCONTO_TRANSBORDO, "-", "Redução de custo de transbordo no C3"),
]
