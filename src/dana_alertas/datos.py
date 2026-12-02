"""Descarga de datos publicos y gratuitos de Open-Meteo (sin clave). Cada funcion devuelve datos ya ordenados por zona."""
import requests

from . import configuracion as cfg

URL_PREVISION = "https://api.open-meteo.com/v1/forecast"
URL_CAUDAL = "https://flood-api.open-meteo.com/v1/flood"
URL_MAR = "https://marine-api.open-meteo.com/v1/marine"


def _pedir(url: str, parametros: dict) -> list[dict]:
    """Hace la peticion. Con varias coordenadas Open-Meteo devuelve una lista; con una sola, un diccionario."""
    respuesta = requests.get(url, params=parametros, timeout=120)
    respuesta.raise_for_status()
    datos = respuesta.json()
    return datos if isinstance(datos, list) else [datos]


def _coordenadas() -> dict:
    nombres = list(cfg.ZONAS)
    return {
        "nombres": nombres,
        "latitude": ",".join(str(cfg.ZONAS[n][0]) for n in nombres),
        "longitude": ",".join(str(cfg.ZONAS[n][1]) for n in nombres),
    }


def descargar_prevision() -> dict:
    """Por zona: horas, lluvia (mm/h), CAPE y humedad del suelo, con el modelo europeo ECMWF."""
    c = _coordenadas()
    bloques = _pedir(URL_PREVISION, {
        "latitude": c["latitude"], "longitude": c["longitude"], "models": "ecmwf_ifs025",
        "hourly": "precipitation,cape,soil_moisture_0_to_7cm",
        "forecast_days": cfg.DIAS_DE_PREVISION + 1, "timezone": "UTC"})
    return dict(zip(c["nombres"], (b["hourly"] for b in bloques)))


def descargar_caudal() -> dict:
    """Por zona: caudal previsto diario y caudal medio del rio mas cercano (m3/s). Puede faltar en algunas zonas."""
    c = _coordenadas()
    try:
        bloques = _pedir(URL_CAUDAL, {
            "latitude": c["latitude"], "longitude": c["longitude"],
            "daily": "river_discharge,river_discharge_mean", "forecast_days": cfg.DIAS_DE_PREVISION})
    except requests.RequestException:
        return {}
    return dict(zip(c["nombres"], (b["daily"] for b in bloques)))


def descargar_temperatura_mar() -> dict:
    """Por zona: temperatura del mar (grados). Solo tiene sentido en costa; en el interior devuelve vacio."""
    c = _coordenadas()
    try:
        bloques = _pedir(URL_MAR, {
            "latitude": c["latitude"], "longitude": c["longitude"],
            "hourly": "sea_surface_temperature", "forecast_days": 1})
    except requests.RequestException:
        return {}
    return dict(zip(c["nombres"], (b.get("hourly", {}) for b in bloques)))
