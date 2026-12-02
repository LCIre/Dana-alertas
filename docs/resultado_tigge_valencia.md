# TIGGE: la DANA de Valencia (29-oct-2024) vista por el conjunto de 50 predicciones

Script: `backtests/tigge_valencia.py`. Datos: TIGGE (ECMWF), descargados de ECDS el 2-dic-2026. Solo investigación no comercial.

Cada fila dice cuántas de las 50 predicciones preveían más de 60 mm y más de 80 mm en las 24 h del 29-oct-2024,
según la fecha en que se hizo la predicción.

| Antelación | En el punto de Valencia: > 60 mm | > 80 mm | Mediana | Máximo de todo el recuadro: > 60 mm | > 80 mm |
|---|---|---|---|---|---|
| 4 días (25 oct) | 62 % | 46 % | 77 mm | 98 % | 82 % |
| 3 días (26 oct) | 78 % | 60 % | 94 mm | 100 % | 84 % |
| 2 días (27 oct) | 88 % | 68 % | 92 mm | 100 % | 98 % |
| 1 día (28 oct) | 90 % | 74 % | 97 mm | 100 % | 100 % |

## Cómo leerlo (para principiantes)

- Con 3-4 días de antelación el conjunto ya daba una probabilidad alta (60-78 % en el punto de Valencia) de más de 60 mm. Un solo valor no dice eso.
- La probabilidad **sube** según se acerca el día: es lo esperable.
- **Usa la columna del punto de Valencia.** La columna "máximo del recuadro" toma la mayor lluvia de cualquier celda de toda la zona pedida; eso infla la probabilidad y **no es comparable** con un umbral por zona.

## Limitaciones

- **Un solo caso, y es un evento que sí ocurrió.** No sabemos cuántas falsas alarmas habría dado: falta medir días sin evento.
- Falta la predicción del 24 de oct (solo hay del 25 al 28).
- La rejilla de TIGGE es gruesa (unos 0,5 grados, decenas de km): una celda promedia la lluvia de una zona grande.
- La precipitación de TIGGE es acumulada desde el inicio de cada predicción; aquí se resta para sacar las 24 h.
- Es la base de la Fase 1 de la hoja de ruta (probabilidad con TIGGE), todavía sin integrar en la página.
