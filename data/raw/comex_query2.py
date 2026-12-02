import json,urllib.request
def q(url,body):
    req=urllib.request.Request(url,data=json.dumps(body).encode(),headers={'Content-Type':'application/json','User-Agent':'Mozilla/5.0'})
    return json.load(urllib.request.urlopen(req,timeout=280))
out={}
for prod in ["1201","1005","5201","0202"]:
    body={"flow":"export","monthDetail":False,"period":{"from":"2025-01","to":"2025-12"},
          "filters":[{"filter":"state","values":[51]},{"filter":"heading","values":[prod]}],
          "details":["urf"],"metrics":["metricKG"]}
    try:
        r=q("https://api-comexstat.mdic.gov.br/general?language=pt",body); out[prod]=r['data']['list']; print('MT',prod,len(out[prod]),flush=True)
    except Exception as e: print('MT',prod,'ERR',e,flush=True)
json.dump(out,open('data/raw/comexstat_2025_MT_urf.json','w'),ensure_ascii=False)
# municipal (domicílio fiscal da empresa exportadora)
cities=[5107180,5101852,5100359,5107883,5107859,5102694,5106778,5103353,5107776,5108600,5107743,5107354,5107065,5102702,5100201,5106257,5106281,1506708,1506583,1506138,1502707,1502764,1715705,1705508,1718204]
body={"flow":"export","monthDetail":False,"period":{"from":"2025-01","to":"2025-12"},
      "filters":[{"filter":"city","values":cities}],"details":["city","heading"],"metrics":["metricKG","metricFOB"]}
try:
    r=q("https://api-comexstat.mdic.gov.br/cities?language=pt",body); json.dump(r,open('data/raw/comexstat_2025_municipios.json','w'),ensure_ascii=False); print('cities',len(r['data']['list']))
except Exception as e: print('cities ERR',e)
