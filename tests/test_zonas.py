"""Comprueba que zonas.json está completo y es coherente."""
from src.dana_alertas.zonas import cargar_zonas


def test_hay_166_zonas_sin_repetir():
    zonas = cargar_zonas()
    assert len(zonas) == 166
    assert len({z.codigo for z in zonas}) == 166


def test_coordenadas_en_españa():
    for z in cargar_zonas():
        assert 27 <= z.latitud <= 44 and -19 <= z.longitud <= 5, z.nombre


def test_umbrales_crecientes():
    for z in cargar_zonas():
        for umbrales in (z.umbrales_lluvia_12h_mm, z.umbrales_lluvia_1h_mm):
            assert list(umbrales) == sorted(umbrales) and len(set(umbrales)) == 3, z.nombre


def test_valencia_tiene_los_umbrales_de_costa():
    zona = next(z for z in cargar_zonas() if z.nombre == "Litoral norte de Valencia")
    assert zona.umbrales_lluvia_12h_mm == (60, 100, 180)
