import json,urllib.request,sys
def q(body):
    req=urllib.request.Request("https://api-comexstat.mdic.gov.br/general?language=pt",data=json.dumps(body).encode(),headers={'Content-Type':'application/json','User-Agent':'Mozilla/5.0'})
    return json.load(urllib.request.urlopen(req,timeout=240))
out={}
for uf,code in [('MT',51),('PA',15),('TO',17)]:
    body={"flow":"export","monthDetail":False,"period":{"from":"2025-01","to":"2025-12"},
          "filters":[{"filter":"state","values":[code]},{"filter":"heading","values":["1201","1005","5201","0202","2304"]}],
          "details":["heading","urf"],"metrics":["metricFOB","metricKG"]}
    try:
        r=q(body); out[uf]=r['data']['list']; print(uf,len(out[uf]),flush=True)
    except Exception as e: print(uf,'ERR',e,flush=True)
json.dump(out,open('data/raw/comexstat_2025_uf_urf.json','w'),ensure_ascii=False)
