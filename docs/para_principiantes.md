## Para principiantes: ECMWF, TIGGE y qué es "nuestro" aquí

**No tenemos un modelo meteorológico propio.** Predecir el tiempo exige superordenadores y miles de observaciones. Eso lo hacen otros. Este proyecto usa sus resultados y añade una capa muy pequeña: **reglas de alerta** (umbrales de lluvia y factores que agravan el riesgo) que convierten la previsión en un nivel fácil de entender. No hay aprendizaje automático (ML): las reglas se leen y se pueden discutir una a una.

**ECMWF** (Centro Europeo de Predicción Meteorológica a Plazo Medio) es una organización internacional que produce uno de los mejores modelos del mundo. Hoy usamos su modelo **IFS** a través de Open-Meteo.

**Una predicción frente a un conjunto**

| | Lo que usamos hoy | TIGGE (conjunto) |
|---|---|---|
| Qué es | Una sola predicción ("mañana lloverá 70 mm") | Unas 50 predicciones del mismo día, cada una con un pequeño cambio en el punto de partida |
| Qué resultado da | Un valor | Una **probabilidad** ("en 30 de 50 versiones llueve más de 60 mm, es decir, 60 %") |
| Ventaja | Sencillo y rápido | Muestra cuánta incertidumbre hay; avisa si algunas versiones son extremas |
| Estado en el proyecto | En uso | En prueba, solo para validar (Valencia 2024) |

**TIGGE** es un archivo de previsiones por conjuntos de varios centros meteorológicos. Se descarga del servicio ECDS de ECMWF y tiene retraso, por eso no sirve para el aviso diario en tiempo real, pero sí para comprobar cómo habría funcionado.

