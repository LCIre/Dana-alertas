"""Programa principal: descarga datos, calcula el riesgo por zona y día y escribe docs/index.html y docs/resultado.json.

Uso (desde la carpeta del repositorio):  python -m src.dana_alertas.prevision_hoy"""
import json
from datetime import datetime, timezone
from pathlib import Path

from . import configuracion as cfg
from . import datos, informe
from .calculo import prevision_de_un_dia
from .riesgo import evaluar_zona, NIVELES
from .zonas import Zona, cargar_zonas


def calcular(zonas: list[Zona]) -> list[dict]:
    """Devuelve una fila por zona y día con el resultado ya evaluado."""
    prevision = datos.descargar_prevision(zonas)
    caudal = datos.descargar_caudal(zonas)
    mar = datos.descargar_temperatura_mar(zonas)
    filas = []
    for zona in zonas:
        horario = prevision.get(zona.codigo)
        if not horario or "time" not in horario:
            continue
        fechas = horario["time"]
        for dia in range(cfg.DIAS_DE_PREVISION):
            if dia * 24 + 24 > len(fechas):
                break
            entrada = prevision_de_un_dia(
                horario, dia, caudal.get(zona.codigo, {}),
                mar.get(zona.codigo, {}).get("sea_surface_temperature", []), cfg.VENTANA_AEMET_HORAS)
            resultado = evaluar_zona(zona, entrada)
            filas.append({"codigo": zona.codigo, "zona": f"{zona.nombre} ({zona.provincia})",
                          "fecha": fechas[dia * 24][:10],
                          "lluvia_24h_mm": round(entrada.lluvia_24h_mm, 1),
                          "lluvia_max_12h_mm": round(entrada.lluvia_max_12h_mm, 1),
                          "lluvia_max_1h_mm": round(entrada.lluvia_max_1h_mm, 1),
                          "nivel_lluvia": resultado.nivel_lluvia, "nivel": resultado.nivel_final,
                          "agravantes": resultado.agravantes})
    return filas


def principal() -> None:
    zonas = cargar_zonas()
    filas = calcular(zonas)
    carpeta = Path("docs")
    carpeta.mkdir(exist_ok=True)
    actualizado = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    (carpeta / "resultado.json").write_text(json.dumps({"actualizado": actualizado, "filas": filas},
                                                       ensure_ascii=False, indent=1), encoding="utf-8")
    (carpeta / "index.html").write_text(informe.crear_html(filas, actualizado), encoding="utf-8")
    peor = max((NIVELES.index(f["nivel"]) for f in filas), default=0)
    print(f"Listo. Peor nivel: {NIVELES[peor]}. Zonas: {len(zonas)}.")


if __name__ == "__main__":
    principal()
