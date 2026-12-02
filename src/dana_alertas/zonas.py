"""Las zonas de aviso de AEMET: nombre, punto de referencia y umbrales de lluvia. Se leen de zonas.json."""
import json
from dataclasses import dataclass
from pathlib import Path

ARCHIVO_ZONAS = Path(__file__).with_name("zonas.json")


@dataclass(frozen=True)
class Zona:
    """Una zona de aviso oficial. Los umbrales son (amarillo, naranja, rojo) en milímetros."""
    codigo: str
    nombre: str
    provincia: str
    comunidad: str
    latitud: float
    longitud: float
    umbrales_lluvia_12h_mm: tuple[int, int, int]
    umbrales_lluvia_1h_mm: tuple[int, int, int]


def cargar_zonas(archivo: Path = ARCHIVO_ZONAS) -> list[Zona]:
    """Lee zonas.json y devuelve una lista de Zona ordenada por código."""
    contenido = json.loads(archivo.read_text(encoding="utf-8"))
    zonas = [
        Zona(codigo=z["codigo"], nombre=z["nombre"], provincia=z["provincia"], comunidad=z["comunidad"],
             latitud=z["latitud"], longitud=z["longitud"],
             umbrales_lluvia_12h_mm=tuple(z["umbrales_lluvia_12h_mm"]),
             umbrales_lluvia_1h_mm=tuple(z["umbrales_lluvia_1h_mm"]))
        for z in contenido["zonas"]
    ]
    return sorted(zonas, key=lambda z: z.codigo)
