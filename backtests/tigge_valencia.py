"""TIGGE (conjunto de 50 predicciones del ECMWF) para la DANA de Valencia: ¿qué probabilidad daba cada día?

Para cada fecha de ejecución (25 a 28 oct 2024) cuenta cuántos de los 50 miembros preveían más de 60 y de 80 mm
en las 24 h del 29-oct-2024, tanto en el punto de la ciudad de Valencia como en el máximo de todo el recuadro pedido.

Cómo se usa:
  1. Pide el trabajo a ECDS (Climate Data Store del ECMWF, cuenta gratuita, solo uso de investigación no comercial)
     y apunta su identificador en IDENTIFICADOR_TRABAJO.
  2. Guarda tu token de ECDS (solo el UUID) en un archivo y pasa su ruta con la variable de entorno ARCHIVO_TOKEN.
     Nunca pongas el token en el código ni lo subas a GitHub.
  3. python backtests/tigge_valencia.py   (necesita: pip install eccodes numpy)
Si el trabajo sigue en cola, solo muestra su estado."""
import collections
import json
import os
import sys
import urllib.request

import eccodes
import numpy as np

IDENTIFICADOR_TRABAJO = "9f53ece1-009b-4bc9-ad32-567ce4c596df"
URL_TRABAJOS = "https://ecds.ecmwf.int/api/retrieve/v1/jobs/"
ARCHIVO_RESULTADO = "/tmp/valencia_pf.grib"
LATITUD_VALENCIA, LONGITUD_VALENCIA = 39.47, -0.38
DIA_DEL_EVENTO = 29                      # 29 oct 2024
UMBRALES_MM = (60, 80)


def pedir_api(ruta: str, token: str) -> dict:
    """Consulta la API de ECDS con el token en la cabecera PRIVATE-TOKEN."""
    peticion = urllib.request.Request(URL_TRABAJOS + ruta, headers={"PRIVATE-TOKEN": token})
    return json.load(urllib.request.urlopen(peticion))


def leer_miembros(archivo: str) -> dict:
    """Devuelve {(fecha de ejecución, miembro): {horas desde la ejecución: lluvia acumulada}} (rejilla completa)
    y la posición (índice de rejilla) más cercana a Valencia."""
    acumulada = collections.defaultdict(dict)
    indice_valencia = None
    with open(archivo, "rb") as f:
        while True:
            mensaje = eccodes.codes_grib_new_from_file(f)
            if mensaje is None:
                break
            if indice_valencia is None:
                cercano = eccodes.codes_grib_find_nearest(mensaje, LATITUD_VALENCIA, LONGITUD_VALENCIA)[0]
                indice_valencia = cercano.index
            clave = (eccodes.codes_get(mensaje, "dataDate"), eccodes.codes_get(mensaje, "number"))
            acumulada[clave][eccodes.codes_get(mensaje, "step")] = eccodes.codes_get_values(mensaje)
    return acumulada, indice_valencia


def principal() -> None:
    token = open(os.environ["ARCHIVO_TOKEN"]).read().strip()
    estado = pedir_api(IDENTIFICADOR_TRABAJO, token)["status"]
    print("Estado del trabajo:", estado)
    if estado != "successful":
        sys.exit()
    enlace = pedir_api(IDENTIFICADOR_TRABAJO + "/results", token)["asset"]["value"]["href"]
    urllib.request.urlretrieve(enlace, ARCHIVO_RESULTADO)
    acumulada, indice_valencia = leer_miembros(ARCHIVO_RESULTADO)
    for fecha in sorted({clave[0] for clave in acumulada}):
        dia_ejecucion = int(str(fecha)[6:])
        hora_inicio = (DIA_DEL_EVENTO - dia_ejecucion) * 24
        hora_fin = hora_inicio + 24
        en_punto, en_recuadro = [], []
        for (fecha_miembro, _), pasos in acumulada.items():
            if fecha_miembro != fecha or hora_inicio not in pasos or hora_fin not in pasos:
                continue
            lluvia_24h = pasos[hora_fin] - pasos[hora_inicio]
            en_punto.append(lluvia_24h[indice_valencia])
            en_recuadro.append(lluvia_24h.max())
        for nombre, valores in (("punto de Valencia", en_punto), ("máximo del recuadro", en_recuadro)):
            if not valores:
                continue
            valores = np.array(valores)
            probabilidades = ", ".join(f"P(>{u} mm)={np.mean(valores > u):.0%}" for u in UMBRALES_MM)
            print(f"{fecha} ({hora_inicio} h antes) {nombre}: {len(valores)} miembros, {probabilidades}, "
                  f"mediana {np.median(valores):.0f} mm")


if __name__ == "__main__":
    principal()
