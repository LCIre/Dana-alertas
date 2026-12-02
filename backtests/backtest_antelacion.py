"""Backtest: ¿cuantos dias antes avisaba la prevision de las lluvias extremas reales?

Compara, para cada dia y cada antelacion (1 a 5 dias), la lluvia que PREVEIA el modelo europeo ECMWF
(servicio "previous-runs" de Open-Meteo) con la que realmente cayo (reanalisis ERA5).
Es el "plan B" sin TIGGE: un solo modelo, datos desde 2024.

Uso:  python backtests/backtest_antelacion.py     (tarda unos minutos; guarda backtests/resultado_antelacion.json)"""
import json
import time
from pathlib import Path

import numpy as np
import requests

LATITUDES = (36.8, 37.8, 38.8, 39.8, 40.8, 41.8, 42.8, 43.3)
LONGITUDES = (-8.0, -6.0, -4.0, -2.0, 0.0, 2.0, 3.2)
FECHA_INICIO, FECHA_FIN = "2024-03-01", "2026-11-25"
ANTELACIONES = range(1, 6)
UMBRALES_AVISO_MM = (40, 50, 60)
UMBRAL_EVENTO_MM = 80          # lluvia real que consideramos "evento extremo"


def pedir(url: str, parametros: dict) -> dict:
    """Peticion con reintentos (el servicio gratuito a veces se satura)."""
    for intento in range(4):
        respuesta = requests.get(url, params=parametros, timeout=120)
        if respuesta.status_code == 200:
            return respuesta.json()
        time.sleep(8 * (intento + 1))
    raise RuntimeError(respuesta.text[:200])


def suma_diaria(valores_por_hora: list) -> np.ndarray:
    """Pasa lluvia horaria a diaria (24 horas por dia)."""
    serie = np.array([v if v is not None else np.nan for v in valores_por_hora], float)
    dias = len(serie) // 24
    return np.nansum(serie[:dias * 24].reshape(dias, 24), axis=1)


def descargar_punto(latitud: float, longitud: float) -> dict:
    variables = ",".join(f"precipitation_previous_day{n}" for n in ANTELACIONES)
    comunes = {"latitude": latitud, "longitude": longitud, "start_date": FECHA_INICIO,
               "end_date": FECHA_FIN, "timezone": "UTC"}
    prevision = pedir("https://previous-runs-api.open-meteo.com/v1/forecast",
                      {**comunes, "hourly": variables, "models": "ecmwf_ifs025"})
    real = pedir("https://archive-api.open-meteo.com/v1/archive", {**comunes, "hourly": "precipitation"})
    resultado = {"real": suma_diaria(real["hourly"]["precipitation"])}
    for n in ANTELACIONES:
        resultado[n] = suma_diaria(prevision["hourly"][f"precipitation_previous_day{n}"])
    return resultado


def principal() -> None:
    puntos = [descargar_punto(la, lo) for la in LATITUDES for lo in LONGITUDES]
    dias = min(len(p["real"]) for p in puntos)
    # Cada dia nos quedamos con el maximo de todos los puntos (una DANA golpea zonas concretas).
    real = np.max([p["real"][:dias] for p in puntos], axis=0)
    es_evento = real >= UMBRAL_EVENTO_MM
    print(f"{dias} dias, {int(es_evento.sum())} con >= {UMBRAL_EVENTO_MM} mm reales")
    for umbral in UMBRALES_AVISO_MM:
        for n in ANTELACIONES:
            prevista = np.max([p[n][:dias] for p in puntos], axis=0)
            hay_aviso = prevista >= umbral
            aciertos = int((es_evento & hay_aviso).sum())
            falsas = int((~es_evento & hay_aviso).sum())
            print(f"aviso si prevision >= {umbral} mm, {n} dias antes: aciertos {aciertos}/{int(es_evento.sum())}, dias de falsa alarma {falsas}")


if __name__ == "__main__":
    principal()
