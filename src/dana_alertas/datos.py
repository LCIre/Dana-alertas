"""Descarga de datos públicos y gratuitos de Open-Meteo (sin clave).

Se piden las zonas por tandas (Open-Meteo limita cuántas coordenadas admite cada petición) y se guarda una
caché en disco por día, para no repetir descargas si se vuelve a ejecutar el mismo día."""
import hashlib
import json
import time
from datetime import datetime, timezone
from pathlib import Path

import requests

from . import configuracion as cfg
from .zonas import Zona

URL_PREVISION = "https://api.open-meteo.com/v1/forecast"
URL_CAUDAL = "https://flood-api.open-meteo.com/v1/flood"
URL_MAR = "https://marine-api.open-meteo.com/v1/marine"


def _en_tandas(zonas: list[Zona]):
    """Reparte las zonas en grupos de cfg.ZONAS_POR_TANDA."""
    tamano = cfg.ZONAS_POR_TANDA
    for inicio in range(0, len(zonas), tamano):
        yield zonas[inicio:inicio + tamano]


def _pedir_con_cache(url: str, parametros: dict) -> list[dict]:
    """Hace la petición (con reintentos) y la guarda en caché. Con varias coordenadas Open-Meteo devuelve una
    lista; con una sola, un diccionario: aquí siempre se devuelve una lista."""
    huella = hashlib.sha1(json.dumps([url, parametros], sort_keys=True).encode()).hexdigest()[:16]
    dia = datetime.now(timezone.utc).strftime("%Y%m%d")
    archivo = Path(cfg.CARPETA_CACHE) / f"{dia}_{huella}.json"
    if archivo.exists():
        return json.loads(archivo.read_text(encoding="utf-8"))
    for intento in range(4):
        respuesta = requests.get(url, params=parametros, timeout=120)
        if respuesta.status_code == 200:
            break
        time.sleep(8 * (intento + 1))      # el servicio gratuito a veces se satura: se espera y se reintenta
    respuesta.raise_for_status()
    datos = respuesta.json()
    datos = datos if isinstance(datos, list) else [datos]
    archivo.parent.mkdir(exist_ok=True)
    archivo.write_text(json.dumps(datos), encoding="utf-8")
    time.sleep(cfg.ESPERA_ENTRE_TANDAS_S)
    return datos


def _descargar_por_tandas(url: str, zonas: list[Zona], parametros: dict, clave_bloque: str) -> dict:
    """Devuelve {código de zona: bloque de datos} pidiendo las zonas por tandas."""
    resultado = {}
    for tanda in _en_tandas(zonas):
        bloques = _pedir_con_cache(url, {
            **parametros,
            "latitude": ",".join(str(z.latitud) for z in tanda),
            "longitude": ",".join(str(z.longitud) for z in tanda)})
        for zona, bloque in zip(tanda, bloques):
            resultado[zona.codigo] = bloque.get(clave_bloque, {})
    return resultado


def descargar_prevision(zonas: list[Zona]) -> dict:
    """Por zona: horas, lluvia (mm/h), CAPE y humedad del suelo, con el modelo europeo ECMWF."""
    return _descargar_por_tandas(URL_PREVISION, zonas, {
        "models": "ecmwf_ifs025", "hourly": "precipitation,cape,soil_moisture_0_to_7cm",
        "forecast_days": cfg.DIAS_DE_PREVISION + 1, "timezone": "UTC"}, "hourly")


def descargar_caudal(zonas: list[Zona]) -> dict:
    """Por zona: caudal previsto diario y caudal medio del río más cercano (m³/s). Puede faltar en algunas zonas."""
    try:
        return _descargar_por_tandas(URL_CAUDAL, zonas, {
            "daily": "river_discharge,river_discharge_mean", "forecast_days": cfg.DIAS_DE_PREVISION}, "daily")
    except requests.RequestException:
        return {}


def descargar_temperatura_mar(zonas: list[Zona]) -> dict:
    """Por zona: temperatura del mar (grados). Solo tiene sentido en la costa; en el interior queda vacío."""
    try:
        return _descargar_por_tandas(URL_MAR, zonas, {
            "hourly": "sea_surface_temperature", "forecast_days": 1}, "hourly")
    except requests.RequestException:
        return {}
