"""Compara tres esquemas de aviso con la prevision del dia anterior (ECMWF, previous-runs): solo AEMET, solo propio, combinado."""
import json, time, os, numpy as np, requests
# ciudad: (lat, lon, umbral12h amarillo/naranja/rojo, umbral1h amarillo/naranja/rojo) segun zonas del Anexo 1 elegidas a mano
M60=((60,100,180),(20,40,90)); N=((40,80,120),(15,30,60))
CIU={"Valencia":(39.47,-0.38,M60),"Alicante":(38.35,-0.48,M60),"Castellón":(39.99,-0.04,M60),"Murcia":(37.98,-1.13,((60,100,180),(15,30,60))),
"Almería":(36.84,-2.46,N),"Granada":(37.18,-3.60,N),"Málaga":(36.72,-4.42,N),"Cádiz":(36.53,-6.29,N),"Sevilla":(37.39,-5.99,N),"Badajoz":(38.88,-6.97,N),
"Madrid":(40.42,-3.70,N),"Toledo":(39.86,-4.02,N),"Cuenca":(40.07,-2.13,N),"Albacete":(38.99,-1.86,N),"Zaragoza":(41.65,-0.89,N),
"Barcelona":(41.39,2.17,M60),"Girona":(41.98,2.82,M60),"Tarragona":(41.12,1.25,M60),"Valladolid":(41.65,-4.72,N),"Salamanca":(40.97,-5.66,N),"Burgos":(42.34,-3.70,N),
"Bilbao":(43.26,-2.93,N),"Santander":(43.46,-3.81,N),"A Coruña":(43.37,-8.40,N),"Vigo":(42.24,-8.72,N),"Palma":(39.57,2.65,((60,100,180),(20,40,90)))}
cache=json.load(open("tv_cache.json")) if os.path.exists("tv_cache.json") else {}
t0=time.time()
for c,(la,lo,_) in CIU.items():
    if c in cache: continue
    if time.time()-t0>90: break
    for i in range(4):
        r=requests.get("https://previous-runs-api.open-meteo.com/v1/forecast",params=dict(latitude=la,longitude=lo,start_date="2024-03-01",end_date="2026-11-25",hourly="precipitation_previous_day1",models="ecmwf_ifs025",timezone="UTC"),timeout=120)
        if r.status_code==200: break
        time.sleep(8*(i+1))
    else: continue
    cache[c]=[x or 0 for x in r.json()["hourly"]["precipitation_previous_day1"]]; json.dump(cache,open("tv_cache.json","w"))
print(len(cache),"de",len(CIU))
if len(cache)<len(CIU): raise SystemExit
raw=json.load(open("planb_raw.json"))["puntos"]
n=min(len(v["obs"]) for v in raw.values()); obs=np.max([v["obs"][:n] for v in raw.values()],axis=0)
nivel_aemet=np.zeros(n,int); nivel_propio=np.zeros(n,int); nivel_comb=np.zeros(n,int)
for c,(la,lo,(u12,u1)) in CIU.items():
    h=np.array(cache[c][:n*24],float).reshape(n,24)
    # 12 h consecutivas dentro del dia (ventanas que empiezan a las 0..12) y maximo horario
    v12=np.max([h[:,s:s+12].sum(1) for s in range(13)],axis=0); v1=h.max(1); v24=h.sum(1)
    niv12=(v12>=u12[0]).astype(int)+(v12>=u12[1])+(v12>=u12[2]); niv1=(v1>=u1[0]).astype(int)+(v1>=u1[1])+(v1>=u1[2])
    a=np.maximum(niv12,niv1); p=(v24>=60).astype(int)+(v24>=80)
    both=(a>=1)&(p>=1); comb=np.minimum(np.maximum(a,p)+both,3)  # ambos detectan: sube un nivel
    nivel_aemet=np.maximum(nivel_aemet,a); nivel_propio=np.maximum(nivel_propio,p); nivel_comb=np.maximum(nivel_comb,comb)
for E in (80,50):
    ev=obs>=E; print(f"\nEvento = ERA5 (rejilla 56 puntos) >= {E} mm/dia: {int(ev.sum())} dias de {n}")
    for nom,niv in (("solo AEMET",nivel_aemet),("solo propio 60/80 mm 24h",nivel_propio),("combinado (maximo, +1 si coinciden)",nivel_comb)):
        for umbral,tag in ((1,"aviso (amarillo/ATENCION o mas)"),(2,"naranja/ALTO o mas")):
            al=niv>=umbral
            print(f" {nom:38s} {tag:34s} aciertos {int((ev&al).sum())}/{int(ev.sum())}  falsas {int((~ev&al).sum())}  dias con aviso {int(al.sum())}")
