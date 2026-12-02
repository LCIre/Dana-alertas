"""Programa principal: descarga datos, calcula el riesgo por zona y dia y escribe docs/index.html y docs/resultado.json.

Uso (desde la carpeta del repositorio):  python -m src.dana_alertas.prevision_hoy"""
import json
from datetime import datetime, timezone
from pathlib import Path

from . import configuracion as cfg
from . import datos, informe
from .riesgo import DatosZona, evaluar_zona, NIVELES


def lluvia_acumulada_24h(lluvia_por_hora: list, hora_inicio: int) -> float:
    """Suma la lluvia de 24 horas seguidas a partir de la hora indicada (los datos faltantes cuentan 0)."""
    return sum(valor or 0 for valor in lluvia_por_hora[hora_inicio:hora_inicio + 24])


def _maximo_en_ventana(valores: list, hora_inicio: int):
    ventana = [v for v in valores[hora_inicio:hora_inicio + 24] if v is not None]
    return max(ventana) if ventana else None


def _primero(lista, indice):
    return lista[indice] if lista and indice < len(lista) else None


def calcular() -> list[dict]:
    """Devuelve una fila por zona y dia con el resultado ya evaluado."""
    prevision = datos.descargar_prevision()
    caudal = datos.descargar_caudal()
    mar = datos.descargar_temperatura_mar()
    filas = []
    for zona, horario in prevision.items():
        fechas = horario["time"]
        for dia in range(cfg.DIAS_DE_PREVISION):
            hora_inicio = dia * 24
            if hora_inicio + 24 > len(fechas):
                break
            diario_caudal = caudal.get(zona, {})
            entrada = DatosZona(
                lluvia_24h_mm=lluvia_acumulada_24h(horario["precipitation"], hora_inicio),
                humedad_suelo=_primero(horario["soil_moisture_0_to_7cm"][hora_inicio:hora_inicio + 24], 0),
                cape=_maximo_en_ventana(horario["cape"], hora_inicio),
                caudal_previsto=_primero(diario_caudal.get("river_discharge"), dia),
                caudal_medio=_primero(diario_caudal.get("river_discharge_mean"), dia),
                temperatura_mar=_primero(mar.get(zona, {}).get("sea_surface_temperature"), 0),
            )
            resultado = evaluar_zona(entrada)
            filas.append({"zona": zona, "fecha": fechas[hora_inicio][:10], "lluvia_24h_mm": round(entrada.lluvia_24h_mm, 1),
                          "nivel_lluvia": resultado.nivel_lluvia, "nivel": resultado.nivel_final,
                          "agravantes": resultado.agravantes})
    return filas


def principal() -> None:
    filas = calcular()
    carpeta = Path("docs")
    carpeta.mkdir(exist_ok=True)
    actualizado = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    (carpeta / "resultado.json").write_text(json.dumps({"actualizado": actualizado, "filas": filas},
                                                       ensure_ascii=False, indent=1), encoding="utf-8")
    (carpeta / "index.html").write_text(informe.crear_html(filas, actualizado), encoding="utf-8")
    peor = max((NIVELES.index(f["nivel"]) for f in filas), default=0)
    print(f"Listo. Peor nivel: {NIVELES[peor]}. Zonas: {len(cfg.ZONAS)}.")


if __name__ == "__main__":
    principal()
