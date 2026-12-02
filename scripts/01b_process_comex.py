"""Fluxos OBSERVADOS de exportação por UF de origem da mercadoria × porto (URF) — Comex Stat/MDIC 2025.
Limitação: UF = UF de produção declarada (SG_UF_NCM), não município; não revela a rota interna."""
import csv, os, collections
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); RAW=os.path.join(ROOT,'data','raw'); OUT=os.path.join(ROOT,'data','processed')
PROD={'1201':'Soja em grão','1005':'Milho','2304':'Farelo de soja','5201':'Algodão','0202':'Carne bovina congelada','0201':'Carne bovina fresca/refrig.'}
urf={r['CO_URF']:r['NO_URF'] for r in csv.DictReader(open(os.path.join(RAW,'URF.csv'),encoding='latin-1'),delimiter=';')}
via={r['CO_VIA']:r['NO_VIA'] for r in csv.DictReader(open(os.path.join(RAW,'VIA.csv'),encoding='latin-1'),delimiter=';')}
agg=collections.defaultdict(float)
with open(os.path.join(RAW,'EXP_2025.csv'),encoding='latin-1') as f:
    for r in csv.DictReader(f,delimiter=';'):
        uf=r['SG_UF_NCM']
        if uf not in('MT','PA','TO','MA','GO'): continue
        sh4=r['CO_NCM'][:4]
        if sh4 not in PROD: continue
        agg[(uf,PROD[sh4],urf.get(r['CO_URF'],r['CO_URF']),via.get(r['CO_VIA'],r['CO_VIA']))]+=float(r['KG_LIQUIDO'])
tot=collections.defaultdict(float)
for (uf,p,u,v),kg in agg.items(): tot[(uf,p)]+=kg
with open(os.path.join(OUT,'comex_exportacao_uf_porto_2025.csv'),'w',newline='',encoding='utf-8') as f:
    w=csv.writer(f); w.writerow(['uf_origem','produto','urf_saida','via','toneladas','participacao_uf_produto_pct','ano','fonte','classificacao'])
    for k,kg in sorted(agg.items(),key=lambda x:(x[0][0],x[0][1],-x[1])):
        if kg<1e6: continue
        w.writerow([*k,round(kg/1000),round(100*kg/tot[k[:2]],1),2025,'MDIC/Comex Stat EXP_2025.csv (base NCM)','DADO OFICIAL (observado)'])
for uf in ('MT','PA','TO'):
    for p in ('Soja em grão','Milho'):
        print(uf,p,round(tot[(uf,p)]/1e9,2),'Mt')
        for k,kg in sorted([x for x in agg.items() if x[0][:2]==(uf,p)],key=lambda x:-x[1])[:7]: print('   ',k[2],'|',k[3],round(kg/1e9,2),f'{100*kg/tot[(uf,p)]:.1f}%')
