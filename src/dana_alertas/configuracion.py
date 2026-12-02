"""Valores fijos del proyecto: zonas vigiladas y umbrales.

Todos los umbrales son PROVISIONALES: salen de pruebas con datos de 2024-2026
(ver README, apartado "Qué se ha validado (y qué no)"). Cámbialos aquí y en ningún otro sitio."""

# Las 166 zonas de aviso de AEMET (con coordenadas y umbrales) están en zonas.json, junto a este archivo.

# Esquema de aviso por lluvia:
#   "aemet"     -> solo los umbrales oficiales de AEMET de cada zona (12 h y 1 h)
#   "propio"    -> solo nuestros umbrales (60 y 80 mm en 24 h)
#   "combinado" -> el más alto de los dos, y sube un nivel si los dos avisan a la vez
ESQUEMA = "combinado"
ESQUEMAS_VALIDOS = ("aemet", "propio", "combinado")

# Tamaño de la ventana móvil para el esquema de AEMET (horas seguidas dentro de las 24 h de cada día)
VENTANA_AEMET_HORAS = 12

# Descarga: cuántas zonas se piden a Open-Meteo de una vez, y segundos de espera entre tandas
ZONAS_POR_TANDA = 40
ESPERA_ENTRE_TANDAS_S = 2
CARPETA_CACHE = ".cache_open_meteo"   # no se sube a GitHub (ver .gitignore)

# Niveles de aviso por lluvia prevista en 24 h (milímetros = litros por metro cuadrado).
UMBRAL_ATENCION_MM = 60
UMBRAL_ALTO_MM = 80

# Agravantes: condiciones que empeoran el efecto de la lluvia (no predicen cuánto lloverá).
UMBRAL_SUELO_HUMEDO = 0.35        # m³/m³ en los primeros 7 cm: suelo casi saturado
UMBRAL_CAPE = 800                 # J/kg: energía disponible para tormentas fuertes (ver Glosario)
UMBRAL_CAUDAL_RELATIVO = 2.0      # caudal previsto / caudal medio del río
CAUDAL_MEDIO_MINIMO = 1.0         # m³/s: por debajo, no hay un río relevante cerca y se ignora
UMBRAL_MAR_CALIDO = 22.0          # grados: un mar cálido aporta humedad y tormentas
AGRAVANTES_PARA_SUBIR_NIVEL = 2   # con tantos agravantes, el nivel sube un escalón

DIAS_DE_PREVISION = 3
