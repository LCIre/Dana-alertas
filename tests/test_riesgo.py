"""Pruebas de la logica de riesgo. Ejecutar con:  python -m pytest"""
from src.dana_alertas.riesgo import DatosZona, evaluar_zona, nivel_por_lluvia, detectar_agravantes, subir_nivel


def test_niveles_por_lluvia():
    assert nivel_por_lluvia(10) == "SIN AVISO"
    assert nivel_por_lluvia(60) == "ATENCION"
    assert nivel_por_lluvia(79.9) == "ATENCION"
    assert nivel_por_lluvia(80) == "ALTO"


def test_dato_ausente_no_es_agravante():
    assert detectar_agravantes(DatosZona(lluvia_24h_mm=70)) == []


def test_rio_irrelevante_se_ignora():
    datos = DatosZona(lluvia_24h_mm=70, caudal_previsto=50, caudal_medio=0.2)
    assert "rio cercano con caudal alto" not in detectar_agravantes(datos)


def test_dos_agravantes_suben_un_nivel():
    datos = DatosZona(lluvia_24h_mm=65, humedad_suelo=0.4, cape=1200)
    resultado = evaluar_zona(datos)
    assert resultado.nivel_lluvia == "ATENCION" and resultado.nivel_final == "ALTO"


def test_un_agravante_no_sube_nivel():
    assert evaluar_zona(DatosZona(lluvia_24h_mm=65, humedad_suelo=0.4)).nivel_final == "ATENCION"


def test_sin_lluvia_los_agravantes_no_crean_aviso():
    datos = DatosZona(lluvia_24h_mm=5, humedad_suelo=0.5, cape=2000, temperatura_mar=26)
    assert evaluar_zona(datos).nivel_final == "SIN AVISO"


def test_no_pasa_de_muy_alto():
    assert subir_nivel("MUY ALTO") == "MUY ALTO"
