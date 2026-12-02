# Dana-alertas

Página web **experimental** que estima, con datos públicos y gratuitos, el riesgo de lluvias extremas
(del tipo DANA, como la de Valencia de octubre de 2024) en las 166 zonas de aviso de AEMET (península, Baleares y Canarias, según las zonas oficiales), de 1 a 3 días vista.

> **No es un aviso oficial.** Para avisos reales, mira siempre AEMET (https://www.aemet.es) y Protección Civil.

## Qué mide (y qué no)

Una DANA es una situación atmosférica (una bolsa de aire frío en altura), no una cantidad de lluvia.
Este proyecto **no detecta la DANA**: mide la **lluvia extrema prevista en 24 horas** como indicador de que
puede haber una situación peligrosa.

## Cómo funciona

1. Cada día (y cuando pulsas "Run workflow" en la pestaña *Actions*), GitHub ejecuta `src/dana_alertas/prevision_hoy.py`.
2. Descarga de [Open-Meteo](https://open-meteo.com) la previsión del modelo europeo ECMWF: lluvia, CAPE y humedad del suelo; además, el caudal de los ríos y la temperatura del mar.
3. Calcula para cada zona y día un **nivel por lluvia** con uno de tres esquemas (`ESQUEMA` en `configuracion.py`): `aemet` (umbrales oficiales de cada zona en 12 h móviles y en 1 h: amarillo = ATENCIÓN, naranja = ALTO, rojo = MUY ALTO), `propio` (60 mm = ATENCIÓN y 80 mm = ALTO en 24 h, criterio nuestro) o `combinado` (el más alto de los dos, y sube un nivel si coinciden; es el que se usa por defecto).
4. Los **agravantes** no predicen cuánto lloverá, solo cuánto puede empeorar el efecto: suelo muy húmedo, energía de tormenta alta (CAPE), río cercano con caudal alto, mar caliente. Con dos o más, el nivel sube un escalón. Sin lluvia relevante no hay aviso, sea cual sea el agravante.
5. Escribe `docs/index.html` (la página) y `docs/resultado.json`, y la publica en GitHub Pages.

### Comparación con los umbrales oficiales de AEMET

AEMET (Plan Meteoalerta, Anexo 1, versión de 2022:
https://www.aemet.es/documentos/es/eltiempo/prediccion/avisos/plan_meteoalerta/METEOALERTA_ANX1_Umbrales_y_niveles_de_aviso.pdf)
avisa por lluvia acumulada en **12 horas y en 1 hora**, con un umbral distinto para cada zona de aviso.
Ejemplos: litoral de Valencia, 12 h: 60 / 100 / 180 mm (amarillo / naranja / rojo), 1 h: 20 / 40 / 90 mm;
Madrid, 12 h: 40 / 80 / 120 mm, 1 h: 15 / 30 / 60 mm. El esquema `aemet` usa exactamente esos umbrales (están en `src/dana_alertas/zonas.json`, 166 zonas); el esquema `propio` usa 24 h y un umbral único, así que no son equivalentes.

## Qué se ha validado (y qué no) - LIMITACIONES

Se probaron 12 días de lluvia extrema real (76 a 119 mm, de marzo de 2024 a noviembre de 2026) con la previsión del día anterior
y las 166 zonas de aviso (`backtests/simular_caso.py`, resultados en `docs/caso_*.html`):

- **Con las 166 zonas y el esquema combinado hubo aviso en al menos una zona en 10 de 12 días.** Sin aviso en ninguna zona: 31/10/2025 y 20/01/2026 (el modelo preveía 53 y 51 mm). Con las 26 ciudades de antes eran 6 de 12: cubrir todas las zonas encuentra más lluvias, pero **no se ha comprobado que el aviso caiga en la zona donde llovió de verdad** (falta localizar cada evento), así que "10 de 12" puede contar avisos en otro sitio.
- Valencia 29/10/2024: MUY ALTO (115 mm previstos). Con la previsión a 1, 2 y 3 días el backtest de Valencia da ATENCIÓN (aemet), ALTO (propio) y MUY ALTO (combinado): `python -m src.dana_alertas.backtest_valencia`.
- **Madrid, marzo-abril 2024** (borrasca Nelson, Semana Santa): el máximo fue de unos 23 mm en 24 h y 6 mm en 1 h (ERA5 y previsión), y ningún esquema avisa; es correcto con estos umbrales. El riesgo de entonces fue lluvia persistente varios días, que estas reglas de 24 h no miden.
- Con una rejilla de 56 puntos, `backtests/backtest_antelacion.py` acierta más que las 26 ciudades: con aviso desde 60 mm, 8 de 10 lluvias de 80 mm o más a 1 día, 9 de 10 a 2 días, 8 de 10 a 3 días y 6 de 10 a 4-5 días, con unos 16-25 días de falsa alarma en casi tres años.
- **Falsas alarmas con las 166 zonas y los agravantes: todavía no medidas.** El esquema combinado y los agravantes suben niveles con facilidad (varios casos salen MUY ALTO), y eso puede dar muchas falsas alarmas.
- **Los umbrales (60/80 mm, suelo 0,35, CAPE 800, caudal x2, mar 22 grados) son provisionales y no están validados.** Los agravantes (suelo, CAPE, caudal, mar) no se han validado como tales: la humedad del suelo sola no mejora la previsión de lluvia (por eso se usa como agravante, no para predecir milímetros).
- **La "realidad" es ERA5** (un reanálisis), que infravalora la lluvia muy local; no son estaciones.
- **Un solo modelo (ECMWF)** y solo datos desde 2024 (unos 10-12 eventos): no se pueden calibrar probabilidades.
- **El caudal de río no ve ramblas pequeñas** (p. ej. el Poyo en 2024): en Valencia no activó ningún agravante. La temperatura del mar y el caudal faltan en algunas zonas o fechas, y entonces no cuentan.

Por todo ello esta página **no debe usarse para tomar decisiones de seguridad**.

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

## Glosario

- **DANA** (depresión aislada en niveles altos): bolsa de aire frío en altura separada de la corriente general, que puede quedarse casi parada varios días y provocar lluvias muy intensas. Fuente: [AEMET, Meteoglosario](https://meteoglosario.aemet.es/es/termino/219_dana-o-gota-fria).
- **CAPE** (energía potencial convectiva disponible): mide cuánta energía tiene la atmósfera para que una burbuja de aire caliente y húmedo suba con fuerza y forme tormentas fuertes. Se mide en julios por kilogramo (J/kg). Cuanto mayor es, más fuertes pueden ser las tormentas. En España valores bastante menores que los de Estados Unidos ya pueden indicar una inestabilidad importante. Aquí usamos **800 J/kg** como umbral propio de agravante (AEMET usa 500 J/kg para separar entornos de "alto CAPE" en sus guías de diagnóstico convectivo). Fuente: [AEMET, Nota técnica 17, Guía de campos y parámetros operativos de interés en el diagnóstico convectivo](https://www.aemet.es/documentos/es/conocermas/recursos_en_linea/publicaciones_y_estudios/publicaciones/NT_17_AEMET/NT17_diagnostico_convectivo.pdf).
- **mm de lluvia**: milímetros de lluvia = litros por metro cuadrado.
- **ERA5**: reanálisis del Copernicus/ECMWF; reconstruye el tiempo pasado combinando observaciones y un modelo. Lo usamos como "lo que pasó", aunque no son estaciones.
- **ECMWF**: Centro Europeo de Predicción Meteorológica a Plazo Medio; su modelo es el que usamos.
- **TIGGE**: archivo de previsiones por conjuntos de 13 centros meteorológicos (desde 2006), disponible con 48 horas de retraso. Todavía no se usa aquí.
- **Ensemble (conjunto)**: la misma previsión repetida muchas veces (p. ej. 50) con pequeños cambios de partida; si muchas superan 80 mm, la probabilidad de lluvia extrema es mayor.
- **AUC**: medida de 0,5 (azar) a 1 (perfecto) de lo bien que un indicador separa los días peligrosos de los demás. Se usó para comparar la humedad del suelo con la previsión de lluvia.
- **IVT** (transporte integrado de vapor de agua): cuánta humedad "viaja" en el aire hacia una zona; es una posible variable futura.
- **Agravante**: condición que empeora el efecto de la lluvia, sin ser lluvia (suelo saturado, río con caudal alto, etc.).
- **Backtest**: probar el método con casos pasados para ver qué habría avisado.

## Estructura

```
src/dana_alertas/
  configuracion.py   umbrales, esquema (aemet / propio / combinado) y ajustes de descarga (aquí se cambian)
  zonas.json         las 166 zonas de aviso de AEMET: nombre, punto de referencia y umbrales de lluvia
  zonas.py           clase Zona y lectura de zonas.json
  datos.py           descarga de datos (Open-Meteo), por tandas y con caché diaria
  calculo.py         pasa las series horarias a lluvia en 12 h / 1 h / 24 h y agravantes (sin internet)
  riesgo.py          clase Prevision y cálculo del nivel (sin internet, con pruebas)
  informe.py         crea la página HTML
  prevision_hoy.py   programa principal
  backtest_valencia.py  prueba con la DANA de Valencia 2024 usando la lógica real
tests/               pruebas automáticas (riesgo, cálculo, zonas.json)
backtests/           comprobaciones con datos pasados (simular_caso, antelación, TIGGE...)
.github/workflows/prevision.yml   ejecución diaria y publicación
```

## Usarlo en tu ordenador

```bash
pip install -r requirements.txt
python -m pytest                           # pruebas
python -m src.dana_alertas.prevision_hoy   # genera docs/index.html
python backtests/backtest_antelacion.py    # comprobación con datos pasados
python -m src.dana_alertas.backtest_valencia  # Valencia 2024 con los tres esquemas
```

## Publicar en GitHub Pages

En el repositorio: *Settings > Pages > Source: GitHub Actions*. Después, *Actions > Previsión diaria > Run workflow*.

## Hoja de ruta (después del commit 2)

El orden importa: cada fase da los datos o la verdad que necesita la siguiente.

1. **Fase 1: probabilidad con TIGGE.** Usar el conjunto de ~50 previsiones (ECDS) para dar "probabilidad de superar 60 y 80 mm" en vez de un solo valor. Es una mejora de las reglas, sin aprendizaje automático. **Primer resultado (Valencia 2024):** con 4 días de antelación, 62 % de las 50 predicciones pasaban de 60 mm en el punto de Valencia, y 90 % con 1 día (detalle y limitaciones en `docs/resultado_tigge_valencia.md`; es un solo caso y sin medir falsas alarmas). Falta validarlo con otros casos antes de integrarlo.
2. **Fase 2: avisos reales de AEMET como verdad.** Descargar el archivo de avisos de AEMET OpenData (desde 18/06/2018, requiere clave gratuita) y compararlo día a día con nuestros niveles. Da muchos más casos que los 12 de ERA5 y mide aciertos, falsos negativos y falsas alarmas contra algo oficial.
3. **Fase 3: regresión logística (solo si hay datos).** Cuando haya **30-50 eventos por región**, probar un modelo estadístico sencillo con pocas variables (lluvia prevista, humedad del suelo, CAPE). Validación dejando eventos fuera (*leave-one-out*). **Solo se adopta si gana claramente a las reglas**; si no, se mantienen las reglas. Riesgo principal: con pocos eventos el modelo se sobreajusta (aprende los casos de memoria).

Otras ideas sin fase asignada:

- Validar los agravantes con caudales reales (SAIH) y daños.
- Avisos por WhatsApp solo para nivel ALTO a 48 h.
- Otras zonas (Canarias necesita otro enfoque).

Licencia MIT. Datos y atribuciones:

- Previsión y reanálisis: Open-Meteo (CC BY 4.0), ECMWF (IFS, TIGGE; CC BY 4.0), ERA5/Copernicus.
- Umbrales de aviso: AEMET, Plan Meteoalerta, Anexo 1 (31-may-2022).
- Zonas de aviso: AEMET, delimitación de zonas Meteoalerta v6 (https://www.aemet.es/es/eltiempo/prediccion/avisos/ayuda). Las coordenadas de `zonas.json` son un punto dentro de cada zona, calculado a partir de ese archivo, que es obra derivada de BDLJE 2017-02-28 CC-BY ign.es, Instituto Geográfico Nacional de España (http://ign.es). Uso sujeto a la nota legal de AEMET (http://www.aemet.es/es/nota_legal).
