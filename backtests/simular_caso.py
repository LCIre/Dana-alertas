"""Reconstruye con datos pasados lo que habria dicho la pagina un dia concreto.

Para cada zona usa:
  - lluvia: la prevision que habia el dia anterior (ECMWF, "previous-runs" de Open-Meteo) para el dia del caso;
  - suelo: humedad ERA5 de los primeros 7 cm a las 00:00 del dia del caso;
  - CAPE: maximo del dia en la prevision archivada ECMWF;
  - caudal: caudal modelado GloFAS (Open-Meteo flood) del dia y su media;
  - mar: temperatura del mar archivada (puede faltar).
Si algun dato no existe para esa fecha, se deja vacio y se indica; nunca se inventa.

Uso:  python backtests/simular_caso.py 2024-10-29 [mas fechas...]   (crea docs/caso_<fecha>.html)"""
import json
import sys
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.dana_alertas import configuracion as cfg  # noqa: E402
from src.dana_alertas.riesgo import DatosZona, evaluar_zona  # noqa: E402
from src.dana_alertas.informe import COLORES  # noqa: E402


def pedir(url: str, parametros: dict) -> dict | None:
    """Devuelve el JSON o None si el servicio no tiene datos para esa peticion."""
    try:
        respuesta = requests.get(url, params=parametros, timeout=90)
        return respuesta.json() if respuesta.status_code == 200 else None
    except requests.RequestException:
        return None


def suma(valores: list) -> float:
    return sum(v or 0 for v in valores)


def datos_de_zona(latitud: float, longitud: float, fecha: str) -> tuple[DatosZona, dict]:
    """Devuelve los datos de la zona y un diccionario con lo que faltaba."""
    comunes = {"latitude": latitud, "longitude": longitud, "start_date": fecha, "end_date": fecha, "timezone": "UTC"}
    faltan = {}
    prevision = pedir("https://previous-runs-api.open-meteo.com/v1/forecast",
                      {**comunes, "hourly": "precipitation_previous_day1,cape", "models": "ecmwf_ifs025"})
    lluvia = suma(prevision["hourly"]["precipitation_previous_day1"]) if prevision else 0.0
    cape_horas = [v for v in (prevision or {}).get("hourly", {}).get("cape", []) if v is not None]
    cape = max(cape_horas) if cape_horas else None
    suelo_resp = pedir("https://archive-api.open-meteo.com/v1/archive", {**comunes, "hourly": "soil_moisture_0_to_7cm"})
    suelo = suelo_resp["hourly"]["soil_moisture_0_to_7cm"][0] if suelo_resp else None
    caudal_resp = pedir("https://flood-api.open-meteo.com/v1/flood",
                        {"latitude": latitud, "longitude": longitud, "start_date": fecha, "end_date": fecha,
                         "daily": "river_discharge,river_discharge_mean"})
    caudal = caudal_resp["daily"]["river_discharge"][0] if caudal_resp else None
    caudal_medio = caudal_resp["daily"]["river_discharge_mean"][0] if caudal_resp else None
    mar_resp = pedir("https://marine-api.open-meteo.com/v1/marine", {**comunes, "hourly": "sea_surface_temperature"})
    mar = (mar_resp or {}).get("hourly", {}).get("sea_surface_temperature", [None])[12]
    for nombre, valor in (("suelo", suelo), ("CAPE", cape), ("caudal", caudal), ("mar", mar)):
        if valor is None:
            faltan[nombre] = True
    return DatosZona(lluvia, suelo, cape, caudal, caudal_medio, mar), faltan


def motivo(datos: DatosZona, resultado, faltan: dict) -> str:
    partes = [f"lluvia prevista {datos.lluvia_24h_mm:.0f} mm"]
    partes += resultado.agravantes
    if resultado.nivel_final != resultado.nivel_lluvia:
        partes.append("sube un nivel por agravantes")
    if faltan:
        partes.append("sin dato de: " + ", ".join(faltan))
    return "; ".join(partes)


def crear_pagina(fecha: str) -> Path:
    filas = []
    for zona, (latitud, longitud) in cfg.ZONAS.items():
        datos, faltan = datos_de_zona(latitud, longitud, fecha)
        resultado = evaluar_zona(datos)
        filas.append((zona, datos, resultado, faltan))
    orden = list(COLORES)
    filas.sort(key=lambda f: (-orden.index(f[2].nivel_final), -f[1].lluvia_24h_mm))
    cuerpo = ""
    for zona, datos, resultado, faltan in filas[:12]:
        cuerpo += (f'<tr style="background:{COLORES[resultado.nivel_final]}"><td>{zona}</td>'
                   f'<td>{resultado.nivel_final}</td><td>{motivo(datos, resultado, faltan)}</td></tr>')
    html = f"""<!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<style>body{{font-family:sans-serif;max-width:760px;margin:auto;padding:8px}}table{{border-collapse:collapse;width:100%}}
td,th{{border:1px solid #ccc;padding:4px;font-size:13px}}</style></head><body>
<h2>Que habria dicho la pagina el {fecha}</h2><p>Reconstruccion con datos pasados (prevision del dia anterior). Prueba, no oficial. Las 12 zonas con mas riesgo:</p>
<table><tr><th>Zona</th><th>Nivel</th><th>Motivos</th></tr>{cuerpo}</table></body></html>"""
    destino = Path("docs") / f"caso_{fecha}.html"
    destino.parent.mkdir(exist_ok=True)
    destino.write_text(html, encoding="utf-8")
    resumen = [{"zona": z, "nivel": r.nivel_final, "nivel_lluvia": r.nivel_lluvia, "lluvia": round(d.lluvia_24h_mm), "motivo": motivo(d, r, f)} for z, d, r, f in filas]
    destino.with_suffix(".json").write_text(json.dumps(resumen, ensure_ascii=False), encoding="utf-8")
    return destino


if __name__ == "__main__":
    for fecha_caso in sys.argv[1:]:
        print("Creado", crear_pagina(fecha_caso))
