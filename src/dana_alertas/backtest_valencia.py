"""Backtest de la DANA de Valencia (28-30 oct 2024) con la lógica real del proyecto (riesgo.py).

Para cada zona de la Comunitat Valenciana y cada día, usa la lluvia que el modelo europeo ECMWF PREVEÍA
1, 2 y 3 días antes (servicio "previous-runs" de Open-Meteo) y calcula el nivel de aviso con los tres esquemas.
No usa agravantes (CAPE, suelo...) porque ese servicio no los guarda. Es un solo caso: ilustra, no valida.

Uso (desde la carpeta del repositorio):  python -m src.dana_alertas.backtest_valencia"""
import requests

from . import calculo, configuracion as cfg
from .riesgo import NIVELES, Prevision, evaluar_zona
from .zonas import cargar_zonas

URL_PREVIOUS_RUNS = "https://previous-runs-api.open-meteo.com/v1/forecast"
FECHA_INICIO, FECHA_FIN = "2024-10-27", "2024-10-30"
ANTELACIONES_DIAS = (1, 2, 3)


def descargar_lluvia_prevista(zona, antelacion_dias: int) -> list:
    """Lluvia horaria (mm) que el modelo preveía `antelacion_dias` días antes, entre FECHA_INICIO y FECHA_FIN."""
    variable = f"precipitation_previous_day{antelacion_dias}"
    respuesta = requests.get(URL_PREVIOUS_RUNS, params={
        "latitude": zona.latitud, "longitude": zona.longitud, "start_date": FECHA_INICIO, "end_date": FECHA_FIN,
        "hourly": variable, "models": "ecmwf_ifs025", "timezone": "UTC"}, timeout=120)
    respuesta.raise_for_status()
    return respuesta.json()["hourly"][variable]


def principal() -> None:
    zonas = [z for z in cargar_zonas() if "Valenciana" in z.comunidad]
    print(f"Zonas de la Comunitat Valenciana: {len(zonas)}. Esquemas: {cfg.ESQUEMAS_VALIDOS}")
    for antelacion in ANTELACIONES_DIAS:
        print(f"\n=== Previsión hecha {antelacion} día(s) antes ===")
        for dia in range(4):
            fecha = f"2024-10-{27 + dia}"
            peor = {esquema: "SIN AVISO" for esquema in cfg.ESQUEMAS_VALIDOS}
            lluvia_maxima = 0.0
            for zona in zonas:
                horas = descargar_lluvia_prevista(zona, antelacion)[dia * 24:dia * 24 + 24]
                prevision = Prevision(
                    lluvia_24h_mm=sum(v or 0 for v in horas),
                    lluvia_max_12h_mm=calculo.suma_maxima_en_ventana(horas, cfg.VENTANA_AEMET_HORAS),
                    lluvia_max_1h_mm=calculo.suma_maxima_en_ventana(horas, 1))
                lluvia_maxima = max(lluvia_maxima, prevision.lluvia_24h_mm)
                for esquema in cfg.ESQUEMAS_VALIDOS:
                    nivel = evaluar_zona(zona, prevision, esquema).nivel_final
                    if _orden(nivel) > _orden(peor[esquema]):
                        peor[esquema] = nivel
            print(f"{fecha}: lluvia máx. en una zona {lluvia_maxima:5.1f} mm | peor nivel -> "
                  + " | ".join(f"{e}: {n}" for e, n in peor.items()))


def _orden(nivel: str) -> int:
    return NIVELES.index(nivel)


if __name__ == "__main__":
    principal()
