"""Reconstruye con datos pasados lo que habría dicho la página un día concreto.

Para cada una de las 166 zonas de aviso usa:
  - lluvia: la previsión que había el día anterior (ECMWF, "previous-runs" de Open-Meteo) para el día del caso;
  - suelo: humedad ERA5 de los primeros 7 cm a las 00:00 del día del caso;
  - CAPE: máximo del día en la previsión archivada ECMWF;
  - caudal: caudal modelado GloFAS (Open-Meteo flood) del día y su media;
  - mar: temperatura del mar archivada (puede faltar).
Si algún dato no existe para esa fecha, se deja vacío y se indica; nunca se inventa.

Usa el esquema de configuracion.py (por defecto "combinado": umbrales AEMET + propios).
Uso:  python backtests/simular_caso.py 2024-10-29 [más fechas...]   (crea docs/caso_<fecha>.html y .json)"""
import json
import sys
import time
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.dana_alertas import calculo, configuracion as cfg  # noqa: E402
from src.dana_alertas.informe import COLORES  # noqa: E402
from src.dana_alertas.riesgo import Prevision, evaluar_zona, NIVELES  # noqa: E402
from src.dana_alertas.zonas import cargar_zonas  # noqa: E402


def pedir(url: str, parametros: dict) -> list | None:
    """Devuelve una lista de bloques (uno por coordenada) o None si el servicio no tiene datos para esa petición."""
    for intento in range(3):
        try:
            respuesta = requests.get(url, params=parametros, timeout=120)
        except requests.RequestException:
            return None
        if respuesta.status_code == 200:
            datos = respuesta.json()
            return datos if isinstance(datos, list) else [datos]
        if respuesta.status_code != 429:
            return None
        time.sleep(20 * (intento + 1))
    return None


def previsiones_de_la_tanda(tanda: list, fecha: str) -> list[tuple[Prevision, dict]]:
    """Para un grupo de zonas devuelve (Prevision, qué datos faltan) de cada una, para el día `fecha`."""
    comunes = {"latitude": ",".join(str(z.latitud) for z in tanda), "longitude": ",".join(str(z.longitud) for z in tanda),
               "start_date": fecha, "end_date": fecha, "timezone": "UTC"}
    previsto = pedir("https://previous-runs-api.open-meteo.com/v1/forecast",
                     {**comunes, "hourly": "precipitation_previous_day1,cape", "models": "ecmwf_ifs025"})
    suelo = pedir("https://archive-api.open-meteo.com/v1/archive", {**comunes, "hourly": "soil_moisture_0_to_7cm"})
    caudal = pedir("https://flood-api.open-meteo.com/v1/flood", {**comunes, "daily": "river_discharge,river_discharge_mean"})
    mar = pedir("https://marine-api.open-meteo.com/v1/marine", {**comunes, "hourly": "sea_surface_temperature"})
    resultado = []
    for posicion in range(len(tanda)):
        horas = previsto[posicion]["hourly"] if previsto else {}
        lluvia = horas.get("precipitation_previous_day1", [])
        suelo_hora0 = calculo.primero(suelo[posicion]["hourly"]["soil_moisture_0_to_7cm"], 0) if suelo else None
        diario = caudal[posicion]["daily"] if caudal else {}
        temperatura = calculo.primero((mar[posicion].get("hourly", {}) if mar else {}).get("sea_surface_temperature", []), 12)
        prevision = Prevision(
            lluvia_24h_mm=sum(v or 0 for v in lluvia),
            lluvia_max_12h_mm=calculo.suma_maxima_en_ventana(lluvia, cfg.VENTANA_AEMET_HORAS),
            lluvia_max_1h_mm=calculo.suma_maxima_en_ventana(lluvia, 1),
            humedad_suelo=suelo_hora0, cape=calculo.maximo_sin_huecos(horas.get("cape", [])),
            caudal_previsto=calculo.primero(diario.get("river_discharge"), 0),
            caudal_medio=calculo.primero(diario.get("river_discharge_mean"), 0), temperatura_mar=temperatura)
        faltan = {n: True for n, v in (("suelo", prevision.humedad_suelo), ("CAPE", prevision.cape),
                                       ("caudal", prevision.caudal_previsto), ("mar", prevision.temperatura_mar)) if v is None}
        resultado.append((prevision, faltan))
        # una zona sin dato de lluvia no debe parecer "sin lluvia": se avisa
        if not lluvia:
            faltan["lluvia"] = True
    return resultado


def motivo(prevision: Prevision, resultado, faltan: dict) -> str:
    partes = [f"lluvia prevista {prevision.lluvia_24h_mm:.0f} mm en 24 h (máx. {prevision.lluvia_max_12h_mm:.0f} en 12 h, "
              f"{prevision.lluvia_max_1h_mm:.0f} en 1 h)"]
    partes += resultado.agravantes
    if resultado.nivel_final != resultado.nivel_lluvia:
        partes.append("sube un nivel por agravantes")
    if faltan:
        partes.append("sin dato de: " + ", ".join(faltan))
    return "; ".join(partes)


def crear_pagina(fecha: str) -> Path:
    zonas = cargar_zonas()
    filas = []
    for inicio in range(0, len(zonas), cfg.ZONAS_POR_TANDA):
        tanda = zonas[inicio:inicio + cfg.ZONAS_POR_TANDA]
        for zona, (prevision, faltan) in zip(tanda, previsiones_de_la_tanda(tanda, fecha)):
            filas.append((f"{zona.nombre} ({zona.provincia})", prevision, evaluar_zona(zona, prevision), faltan))
        time.sleep(cfg.ESPERA_ENTRE_TANDAS_S)
    filas.sort(key=lambda f: (-NIVELES.index(f[2].nivel_final), -f[1].lluvia_24h_mm))
    cuerpo = ""
    for nombre, prevision, resultado, faltan in filas[:12]:
        cuerpo += (f'<tr style="background:{COLORES[resultado.nivel_final]}"><td>{nombre}</td>'
                   f'<td>{resultado.nivel_final}</td><td>{motivo(prevision, resultado, faltan)}</td></tr>')
    html = f"""<!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<style>body{{font-family:sans-serif;max-width:760px;margin:auto;padding:8px}}table{{border-collapse:collapse;width:100%}}
td,th{{border:1px solid #ccc;padding:4px;font-size:13px}}</style></head><body>
<h2>Qué habría dicho la página el {fecha}</h2><p>Reconstrucción con datos pasados (previsión del día anterior), 166 zonas de aviso de AEMET, esquema {cfg.ESQUEMA}. Prueba, no oficial. Las 12 zonas con más riesgo:</p>
<table><tr><th>Zona</th><th>Nivel</th><th>Motivos</th></tr>{cuerpo}</table></body></html>"""
    destino = Path("docs") / f"caso_{fecha}.html"
    destino.parent.mkdir(exist_ok=True)
    destino.write_text(html, encoding="utf-8")
    resumen = [{"zona": n, "nivel": r.nivel_final, "nivel_lluvia": r.nivel_lluvia, "lluvia": round(p.lluvia_24h_mm),
                "motivo": motivo(p, r, f)} for n, p, r, f in filas]
    destino.with_suffix(".json").write_text(json.dumps(resumen, ensure_ascii=False), encoding="utf-8")
    return destino


if __name__ == "__main__":
    for fecha_caso in sys.argv[1:]:
        print("Creado", crear_pagina(fecha_caso))
