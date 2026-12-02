"""Pruebas de la lógica de riesgo. Ejecutar con:  python -m pytest"""
import pytest

from src.dana_alertas.riesgo import (Prevision, evaluar_zona, nivel_aemet, nivel_por_lluvia, nivel_segun_esquema,
                                     detectar_agravantes, subir_nivel)
from src.dana_alertas.zonas import Zona

# Zona de ejemplo con los umbrales de la costa valenciana (12 h: 60/100/180, 1 h: 20/40/90)
ZONA_COSTA = Zona("774602", "Litoral norte de Valencia", "Valencia", "Comunitat Valenciana",
                  39.57, -0.52, (60, 100, 180), (20, 40, 90))


def test_niveles_por_lluvia():
    assert nivel_por_lluvia(10) == "SIN AVISO"
    assert nivel_por_lluvia(60) == "ATENCIÓN"
    assert nivel_por_lluvia(79.9) == "ATENCIÓN"
    assert nivel_por_lluvia(80) == "ALTO"


def test_dato_ausente_no_es_agravante():
    assert detectar_agravantes(Prevision(lluvia_24h_mm=70)) == []


def test_rio_irrelevante_se_ignora():
    datos = Prevision(lluvia_24h_mm=70, caudal_previsto=50, caudal_medio=0.2)
    assert "río cercano con caudal alto" not in detectar_agravantes(datos)


def test_dos_agravantes_suben_un_nivel():
    datos = Prevision(lluvia_24h_mm=65, humedad_suelo=0.4, cape=1200)
    resultado = evaluar_zona(ZONA_COSTA, datos, esquema="propio")
    assert resultado.nivel_lluvia == "ATENCIÓN" and resultado.nivel_final == "ALTO"


def test_un_agravante_no_sube_nivel():
    datos = Prevision(lluvia_24h_mm=65, humedad_suelo=0.4)
    assert evaluar_zona(ZONA_COSTA, datos, esquema="propio").nivel_final == "ATENCIÓN"


def test_sin_lluvia_los_agravantes_no_crean_aviso():
    datos = Prevision(lluvia_24h_mm=5, humedad_suelo=0.5, cape=2000, temperatura_mar=26)
    assert evaluar_zona(ZONA_COSTA, datos).nivel_final == "SIN AVISO"


def test_no_pasa_de_muy_alto():
    assert subir_nivel("MUY ALTO") == "MUY ALTO"


def test_aemet_usa_el_peor_de_12h_y_1h():
    solo_12h = Prevision(lluvia_24h_mm=70, lluvia_max_12h_mm=100, lluvia_max_1h_mm=5)
    assert nivel_aemet(ZONA_COSTA, solo_12h) == "ALTO"           # 100 mm en 12 h = naranja
    solo_1h = Prevision(lluvia_24h_mm=30, lluvia_max_12h_mm=30, lluvia_max_1h_mm=90)
    assert nivel_aemet(ZONA_COSTA, solo_1h) == "MUY ALTO"        # 90 mm en 1 h = rojo
    assert nivel_aemet(ZONA_COSTA, Prevision(lluvia_24h_mm=10)) == "SIN AVISO"


def test_esquema_combinado():
    # AEMET amarillo (60 mm en 12 h) y nuestro ATENCIÓN (62 mm en 24 h): los dos avisan, sube a ALTO
    ambos = Prevision(lluvia_24h_mm=62, lluvia_max_12h_mm=60)
    assert nivel_segun_esquema(ZONA_COSTA, ambos, "combinado") == "ALTO"
    # Solo avisa el nuestro (62 mm en 24 h, pero repartidos: máx. 30 mm en 12 h): se queda en ATENCIÓN
    solo_propio = Prevision(lluvia_24h_mm=62, lluvia_max_12h_mm=30)
    assert nivel_segun_esquema(ZONA_COSTA, solo_propio, "combinado") == "ATENCIÓN"
    assert nivel_segun_esquema(ZONA_COSTA, solo_propio, "aemet") == "SIN AVISO"


def test_esquema_desconocido_da_error():
    with pytest.raises(ValueError):
        nivel_segun_esquema(ZONA_COSTA, Prevision(lluvia_24h_mm=1), "inventado")
