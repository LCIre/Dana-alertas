"""Calculo del nivel de riesgo. Son funciones simples y sin acceso a internet, por eso se pueden probar."""
from dataclasses import dataclass, field

from . import configuracion as cfg

NIVELES = ["SIN AVISO", "ATENCION", "ALTO", "MUY ALTO"]


@dataclass
class DatosZona:
    """Lo que se sabe de una zona para un dia: lluvia prevista y posibles agravantes (None = sin dato)."""
    lluvia_24h_mm: float
    humedad_suelo: float | None = None
    cape: float | None = None
    caudal_previsto: float | None = None
    caudal_medio: float | None = None
    temperatura_mar: float | None = None


@dataclass
class Resultado:
    nivel_lluvia: str
    nivel_final: str
    agravantes: list[str] = field(default_factory=list)


def nivel_por_lluvia(lluvia_24h_mm: float) -> str:
    """Nivel segun solo la lluvia prevista en 24 h."""
    if lluvia_24h_mm >= cfg.UMBRAL_ALTO_MM:
        return "ALTO"
    if lluvia_24h_mm >= cfg.UMBRAL_ATENCION_MM:
        return "ATENCION"
    return "SIN AVISO"


def detectar_agravantes(datos: DatosZona) -> list[str]:
    """Lista de agravantes presentes. Un dato ausente (None) nunca cuenta como agravante."""
    agravantes = []
    if datos.humedad_suelo is not None and datos.humedad_suelo >= cfg.UMBRAL_SUELO_HUMEDO:
        agravantes.append("suelo muy humedo")
    if datos.cape is not None and datos.cape >= cfg.UMBRAL_CAPE:
        agravantes.append("mucha energia de tormenta (CAPE)")
    hay_rio_relevante = datos.caudal_medio is not None and datos.caudal_medio >= cfg.CAUDAL_MEDIO_MINIMO
    if hay_rio_relevante and datos.caudal_previsto is not None:
        if datos.caudal_previsto / datos.caudal_medio >= cfg.UMBRAL_CAUDAL_RELATIVO:
            agravantes.append("rio cercano con caudal alto")
    if datos.temperatura_mar is not None and datos.temperatura_mar >= cfg.UMBRAL_MAR_CALIDO:
        agravantes.append("mar caliente")
    return agravantes


def subir_nivel(nivel: str) -> str:
    """Sube un escalon (ATENCION -> ALTO, etc.), sin pasar de MUY ALTO."""
    posicion = NIVELES.index(nivel)
    return NIVELES[min(posicion + 1, len(NIVELES) - 1)]


def evaluar_zona(datos: DatosZona) -> Resultado:
    """Combina lluvia y agravantes. Sin lluvia relevante, los agravantes no crean un aviso por si solos."""
    nivel_lluvia = nivel_por_lluvia(datos.lluvia_24h_mm)
    agravantes = detectar_agravantes(datos)
    nivel_final = nivel_lluvia
    if nivel_lluvia != "SIN AVISO" and len(agravantes) >= cfg.AGRAVANTES_PARA_SUBIR_NIVEL:
        nivel_final = subir_nivel(nivel_lluvia)
    return Resultado(nivel_lluvia, nivel_final, agravantes)
