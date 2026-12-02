"""Pasa las series horarias de la previsión a los números que necesita riesgo.py. Sin internet, por eso se puede probar."""
from .riesgo import Prevision


def suma_maxima_en_ventana(lluvia_por_hora: list, horas_de_ventana: int) -> float:
    """La mayor lluvia acumulada en `horas_de_ventana` horas seguidas (ventana móvil). Los huecos cuentan 0."""
    valores = [v or 0 for v in lluvia_por_hora]
    if len(valores) <= horas_de_ventana:
        return sum(valores)
    suma = sum(valores[:horas_de_ventana])
    maxima = suma
    for i in range(horas_de_ventana, len(valores)):
        suma += valores[i] - valores[i - horas_de_ventana]
        maxima = max(maxima, suma)
    return maxima


def maximo_sin_huecos(valores: list):
    """El valor más alto de la lista ignorando los datos que faltan (None). Devuelve None si no hay ninguno."""
    presentes = [v for v in valores if v is not None]
    return max(presentes) if presentes else None


def primero(lista, posicion):
    """lista[posicion] si existe, y None si la lista está vacía o es demasiado corta."""
    return lista[posicion] if lista and posicion < len(lista) else None


def prevision_de_un_dia(horario: dict, dia: int, caudal_diario: dict, temperatura_mar: list,
                        ventana_horas: int) -> Prevision:
    """Construye la Prevision de un día a partir de las series de una zona.

    horario: series horarias (precipitation, cape, soil_moisture_0_to_7cm).
    dia: 0 = el primer día de la descarga, 1 = el siguiente, etc."""
    inicio, fin = dia * 24, dia * 24 + 24
    lluvia_del_dia = horario["precipitation"][inicio:fin]
    return Prevision(
        lluvia_24h_mm=sum(v or 0 for v in lluvia_del_dia),
        lluvia_max_12h_mm=suma_maxima_en_ventana(lluvia_del_dia, ventana_horas),
        lluvia_max_1h_mm=suma_maxima_en_ventana(lluvia_del_dia, 1),
        humedad_suelo=primero(horario["soil_moisture_0_to_7cm"][inicio:fin], 0),
        cape=maximo_sin_huecos(horario["cape"][inicio:fin]),
        caudal_previsto=primero(caudal_diario.get("river_discharge"), dia),
        caudal_medio=primero(caudal_diario.get("river_discharge_mean"), dia),
        temperatura_mar=primero(temperatura_mar, 0),
    )
