import sys, json, requests
sys.path.insert(0,'.')
from src.dana_alertas import calculo, configuracion as cfg
from src.dana_alertas.riesgo import Prevision, evaluar_zona
from src.dana_alertas.zonas import cargar_zonas
zs=[z for z in cargar_zonas() if z.comunidad.startswith('Madrid') or 'Madrid' in z.comunidad]
print([z.nombre for z in zs])
ini,fin="2024-03-01","2024-04-30"
out={}
for z in zs:
    p=dict(latitude=z.latitud,longitude=z.longitud,start_date=ini,end_date=fin,timezone="UTC")
    era=requests.get("https://archive-api.open-meteo.com/v1/archive",params={**p,"hourly":"precipitation"},timeout=90)
    if era.status_code!=200: print(era.status_code,era.text[:100]); sys.exit()
    prev=requests.get("https://previous-runs-api.open-meteo.com/v1/forecast",params={**p,"hourly":"precipitation_previous_day1,precipitation_previous_day2","models":"ecmwf_ifs025"},timeout=90)
    if prev.status_code!=200: print(prev.status_code,prev.text[:100]); sys.exit()
    out[z.codigo]=(era.json()["hourly"],prev.json()["hourly"])
json.dump(out,open('/tmp/w/madrid_raw.json','w'))
print('ok')
