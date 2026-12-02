"""Pruebas de los cálculos con series horarias (sin internet)."""
from src.dana_alertas.calculo import suma_maxima_en_ventana, maximo_sin_huecos, prevision_de_un_dia


def test_ventana_movil_encuentra_la_racha_mas_fuerte():
    lluvia = [0, 0, 10, 20, 30, 0, 0, 5]
    assert suma_maxima_en_ventana(lluvia, 3) == 60
    assert suma_maxima_en_ventana(lluvia, 1) == 30


def test_ventana_mayor_que_la_serie_suma_todo():
    assert suma_maxima_en_ventana([1, 2, 3], 12) == 6


def test_huecos_cuentan_cero():
    assert suma_maxima_en_ventana([None, 5, None], 2) == 5


def test_maximo_sin_huecos():
    assert maximo_sin_huecos([None, 3, 7, None]) == 7
    assert maximo_sin_huecos([None, None]) is None


def test_prevision_de_un_dia_segundo_dia():
    horario = {"precipitation": [0] * 24 + [2] * 24, "cape": [100] * 24 + [900] * 24,
               "soil_moisture_0_to_7cm": [0.2] * 24 + [0.4] * 24}
    p = prevision_de_un_dia(horario, 1, {}, [], 12)
    assert p.lluvia_24h_mm == 48 and p.lluvia_max_12h_mm == 24 and p.lluvia_max_1h_mm == 2
    assert p.cape == 900 and p.humedad_suelo == 0.4 and p.caudal_previsto is None
