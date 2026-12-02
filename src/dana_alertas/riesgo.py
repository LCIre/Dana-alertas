"""Cálculo del nivel de riesgo. Son funciones simples y sin acceso a internet, por eso se pueden probar."""
from dataclasses import dataclass, field

from . import configuracion as cfg
from .zonas import Zona

NIVELES = ["SIN AVISO", "ATENCIÓN", "ALTO", "MUY ALTO"]


@dataclass
class Prevision:
    """Lo que se prevé para una zona en un día: lluvia y posibles agravantes (None = sin dato)."""
    lluvia_24h_mm: float
    lluvia_max_12h_mm: float = 0.0    # la mayor lluvia en 12 h seguidas dentro del día
    lluvia_max_1h_mm: float = 0.0     # la mayor lluvia en una sola hora
    humedad_suelo: float | None = None
    cape: float | None = None
    caudal_previsto: float | None = None
    caudal_medio: float | None = None
    temperatura_mar: float | None = None


@dataclass
class Resultado:
    nivel_lluvia: str   # nivel según el esquema elegido, antes de aplicar agravantes
    nivel_final: str
    agravantes: list[str] = field(default_factory=list)


def nivel_por_lluvia(lluvia_24h_mm: float) -> str:
    """Nivel según solo la lluvia prevista en 24 h."""
    if lluvia_24h_mm >= cfg.UMBRAL_ALTO_MM:
        return "ALTO"
    if lluvia_24h_mm >= cfg.UMBRAL_ATENCION_MM:
        return "ATENCIÓN"
    return "SIN AVISO"


def detectar_agravantes(datos: Prevision) -> list[str]:
    """Lista de agravantes presentes. Un dato ausente (None) nunca cuenta como agravante."""
    agravantes = []
    if datos.humedad_suelo is not None and datos.humedad_suelo >= cfg.UMBRAL_SUELO_HUMEDO:
        agravantes.append("suelo muy húmedo")
    if datos.cape is not None and datos.cape >= cfg.UMBRAL_CAPE:
        agravantes.append("mucha energía de tormenta (CAPE)")
    hay_rio_relevante = datos.caudal_medio is not None and datos.caudal_medio >= cfg.CAUDAL_MEDIO_MINIMO
    if hay_rio_relevante and datos.caudal_previsto is not None:
        if datos.caudal_previsto / datos.caudal_medio >= cfg.UMBRAL_CAUDAL_RELATIVO:
            agravantes.append("río cercano con caudal alto")
    if datos.temperatura_mar is not None and datos.temperatura_mar >= cfg.UMBRAL_MAR_CALIDO:
        agravantes.append("mar caliente")
    return agravantes


def subir_nivel(nivel: str) -> str:
    """Sube un escalón (ATENCIÓN -> ALTO, etc.), sin pasar de MUY ALTO."""
    posicion = NIVELES.index(nivel)
    return NIVELES[min(posicion + 1, len(NIVELES) - 1)]


def _posicion_por_umbrales(valor: float, umbrales: tuple) -> int:
    """0 si no llega al primer umbral; 1, 2 o 3 según cuántos umbrales (amarillo, naranja, rojo) alcanza."""
    return sum(valor >= umbral for umbral in umbrales)


def nivel_aemet(zona: Zona, prevision: Prevision) -> str:
    """Nivel según los umbrales oficiales de AEMET de esta zona: el peor entre la lluvia en 12 h y en 1 h.
    Amarillo = ATENCIÓN, naranja = ALTO, rojo = MUY ALTO."""
    posicion = max(_posicion_por_umbrales(prevision.lluvia_max_12h_mm, zona.umbrales_lluvia_12h_mm),
                   _posicion_por_umbrales(prevision.lluvia_max_1h_mm, zona.umbrales_lluvia_1h_mm))
    return NIVELES[posicion]


def nivel_segun_esquema(zona: Zona, prevision: Prevision, esquema: str) -> str:
    """Aplica el esquema "aemet", "propio" o "combinado" (ver configuracion.py)."""
    if esquema not in cfg.ESQUEMAS_VALIDOS:
        raise ValueError(f"Esquema desconocido: {esquema!r}. Válidos: {cfg.ESQUEMAS_VALIDOS}")
    por_aemet = NIVELES.index(nivel_aemet(zona, prevision))
    propio = NIVELES.index(nivel_por_lluvia(prevision.lluvia_24h_mm))
    if esquema == "aemet":
        return NIVELES[por_aemet]
    if esquema == "propio":
        return NIVELES[propio]
    posicion = max(por_aemet, propio)
    if por_aemet >= 1 and propio >= 1:          # los dos avisan: sube un escalón
        posicion = min(posicion + 1, len(NIVELES) - 1)
    return NIVELES[posicion]


def evaluar_zona(zona: Zona, prevision: Prevision, esquema: str | None = None) -> Resultado:
    """Combina el esquema de lluvia y los agravantes. Sin lluvia relevante, los agravantes no crean un aviso solos."""
    nivel_lluvia = nivel_segun_esquema(zona, prevision, esquema or cfg.ESQUEMA)
    agravantes = detectar_agravantes(prevision)
    nivel_final = nivel_lluvia
    if nivel_lluvia != "SIN AVISO" and len(agravantes) >= cfg.AGRAVANTES_PARA_SUBIR_NIVEL:
        nivel_final = subir_nivel(nivel_lluvia)
    return Resultado(nivel_lluvia, nivel_final, agravantes)
