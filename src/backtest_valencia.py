"""Backtest sencillo: DANA de Valencia (27-30 oct 2024).
Descarga datos horarios de Open-Meteo (modelos de prevision archivados, gratis, sin clave)
sobre unos puntos del este peninsular y calcula un indice de riesgo 0-100.
Es una prueba, NO un aviso oficial ni el modelo final."""
import os
import requests
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

# Puntos de la zona (lat, lon): Valencia, Utiel, Alzira, Castellon, Cuenca
PUNTOS = [(39.47, -0.38), (39.57, -1.20), (39.15, -0.43), (39.99, -0.04), (40.07, -2.13)]
INICIO, FIN = "2024-10-25", "2024-10-31"
VARS = "precipitation,cape,relative_humidity_2m,wind_speed_10m"
IMPACTO = np.datetime64("2024-10-29T12:00")  # dia de la catastrofe


def descargar(lat, lon):
    r = requests.get("https://historical-forecast-api.open-meteo.com/v1/forecast", params={
        "latitude": lat, "longitude": lon, "start_date": INICIO, "end_date": FIN,
        "hourly": VARS, "timezone": "Europe/Madrid"}, timeout=60)
    r.raise_for_status()
    return r.json()["hourly"]


def normaliza(x, lo, hi):
    """Pasa un valor a escala 0-1 entre lo y hi."""
    return np.clip((np.asarray(x, float) - lo) / (hi - lo), 0, 1)


datos = [descargar(la, lo) for la, lo in PUNTOS]
t = np.array(datos[0]["time"], dtype="datetime64[m]")


def media(v):
    # Maximo entre puntos (no media): una DANA golpea zonas concretas
    return np.nanmax([np.array(d[v], float) for d in datos], axis=0)


cape, hum, viento = media("cape"), media("relative_humidity_2m"), media("wind_speed_10m")
lluvia = media("precipitation")

# Indice de riesgo 0-100. Mezcla CAPE (energia), humedad, viento y la lluvia
# que el modelo preve para las SIGUIENTES 24 h (por eso puede avisar antes).
# Se suaviza con media de 6 h.
def lluvia_proximas_24h(x):
    c = np.concatenate([[0], np.cumsum(x)])
    n = len(x)
    return np.array([c[min(i + 24, n)] - c[i] for i in range(n)])

futura = lluvia_proximas_24h(lluvia)
indice = 100 * (0.40 * normaliza(futura, 10, 80) + 0.25 * normaliza(cape, 0, 800)
                + 0.20 * normaliza(hum, 60, 95) + 0.15 * normaliza(viento, 5, 25))
indice = np.convolve(indice, np.ones(6) / 6, mode="same")

UMBRAL = 60
sobre = np.where(indice >= UMBRAL)[0]
if len(sobre):
    primera = t[sobre[0]]
    horas = (IMPACTO - primera) / np.timedelta64(1, "h")
    print(f"El indice supera {UMBRAL} por primera vez: {primera}")
    print(f"Antelacion respecto al 29 oct 12:00: {horas:.0f} horas")
else:
    print(f"El indice nunca supera {UMBRAL}.")
print(f"Indice maximo: {indice.max():.0f} el {t[indice.argmax()]}")

fig, ax = plt.subplots(2, 1, figsize=(10, 6), sharex=True)
ax[0].plot(t, indice, color="crimson", lw=2)
ax[0].axhline(UMBRAL, color="gray", ls="--", label=f"umbral {UMBRAL}")
ax[0].axvline(IMPACTO, color="black", ls=":", label="29 oct 12:00")
ax[0].set_ylabel("Indice de riesgo (0-100)")
ax[0].set_title("Backtest DANA Valencia 2024 (prevision archivada, prueba no oficial)")
ax[0].legend()
ax[1].bar(t, lluvia, width=0.04, color="steelblue")
ax[1].axvline(IMPACTO, color="black", ls=":")
ax[1].set_ylabel("Lluvia maxima (mm/h)")
fig.autofmt_xdate()
os.makedirs("docs", exist_ok=True)
fig.tight_layout()
fig.savefig("docs/backtest_valencia.png", dpi=120)
print("Grafica guardada en docs/backtest_valencia.png")
