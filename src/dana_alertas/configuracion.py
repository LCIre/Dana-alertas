"""Valores fijos del proyecto: zonas vigiladas y umbrales.

Todos los umbrales son PROVISIONALES: salen de pruebas con datos de 2024-2026
(ver README, apartado "Que se ha validado"). Cambialos aqui y nada mas."""

# Zonas vigiladas: nombre -> (latitud, longitud). Son puntos de referencia, no toda la provincia.
ZONAS = {
    "Valencia": (39.47, -0.38), "Alicante": (38.35, -0.48), "Castellon": (39.99, -0.04),
    "Murcia": (37.98, -1.13), "Almeria": (36.84, -2.46), "Granada": (37.18, -3.60),
    "Malaga": (36.72, -4.42), "Cadiz": (36.53, -6.29), "Sevilla": (37.39, -5.99),
    "Badajoz": (38.88, -6.97), "Madrid": (40.42, -3.70), "Toledo": (39.86, -4.02),
    "Cuenca": (40.07, -2.13), "Albacete": (38.99, -1.86), "Zaragoza": (41.65, -0.89),
    "Barcelona": (41.39, 2.17), "Girona": (41.98, 2.82), "Tarragona": (41.12, 1.25),
    "Valladolid": (41.65, -4.72), "Salamanca": (40.97, -5.66), "Burgos": (42.34, -3.70),
    "Bilbao": (43.26, -2.93), "Santander": (43.46, -3.81), "A Coruna": (43.37, -8.40),
    "Vigo": (42.24, -8.72), "Palma": (39.57, 2.65),
}

# Niveles de aviso por lluvia prevista en 24 h (milimetros = litros por metro cuadrado).
UMBRAL_ATENCION_MM = 60
UMBRAL_ALTO_MM = 80

# Agravantes: condiciones que empeoran el efecto de la lluvia (no predicen cuanto llovera).
UMBRAL_SUELO_HUMEDO = 0.35        # m3/m3 en los primeros 7 cm: suelo casi saturado
UMBRAL_CAPE = 800                 # J/kg: energia disponible para tormentas fuertes
UMBRAL_CAUDAL_RELATIVO = 2.0      # caudal previsto / caudal medio del rio
CAUDAL_MEDIO_MINIMO = 1.0         # m3/s: por debajo, no hay un rio relevante cerca y se ignora
UMBRAL_MAR_CALIDO = 22.0          # grados: mar calido alimenta humedad y tormentas
AGRAVANTES_PARA_SUBIR_NIVEL = 2   # con tantos agravantes, el nivel sube un escalon

DIAS_DE_PREVISION = 3
