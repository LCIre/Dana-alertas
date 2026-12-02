# Dana-alertas

Pagina web **experimental** que estima, con datos publicos y gratuitos, el riesgo de lluvias extremas
(del tipo DANA, como la de Valencia de octubre de 2024) en 26 zonas de Espana, de 1 a 3 dias vista.

> **No es un aviso oficial.** Para avisos reales, mira siempre AEMET (https://www.aemet.es) y Proteccion Civil.

## Como funciona

1. Cada dia (y cuando pulsas "Run workflow" en la pestana *Actions*), GitHub ejecuta `src/dana_alertas/prevision_hoy.py`.
2. Descarga de [Open-Meteo](https://open-meteo.com) la prevision del modelo europeo ECMWF: lluvia, CAPE y humedad del suelo; mas el caudal de los rios y la temperatura del mar.
3. Calcula para cada zona y dia un **nivel por lluvia**: ATENCION desde 60 mm en 24 h, ALTO desde 80 mm.
4. Los **agravantes** no predicen cuanto llovera, solo cuanto puede empeorar: suelo muy humedo, energia de tormenta alta (CAPE), rio cercano con caudal alto, mar caliente. Con dos o mas, el nivel sube un escalon. Sin lluvia relevante no hay aviso, sea cual sea el agravante.
5. Escribe `docs/index.html` (la pagina) y `docs/resultado.json`, y la publica en GitHub Pages.

## Que se ha validado (y que no) - LIMITACIONES

Se probaron 12 dias de lluvia extrema real (76 a 119 mm, marzo de 2024 a noviembre de 2026) con la prevision del dia anterior
y las 26 zonas de la pagina (`backtests/simular_caso.py`, resultados en `docs/caso_*.html`):

- **Hubo aviso en 6 de 12.** Fallos (sin aviso): 21/09/2024, 09/10/2024, 05/01/2025, 31/10/2025, 20/01/2026 y 10/11/2026; el modelo preveia entre 40 y 58 mm, por debajo del umbral de 60 mm.
- Valencia 29/10/2024: MUY ALTO (115 mm previstos, suelo humedo y CAPE alto). 04/10/2026 (119 mm reales): ALTO solo gracias a los agravantes, porque el modelo preveia 65 mm.
- Con una rejilla de 56 puntos (no las 26 ciudades) el backtest `backtest_antelacion.py` acierta mas: con aviso desde 60 mm, 8 de 10 lluvias de 80 mm o mas a 1 dia, 9 de 10 a 2 dias, 8 de 10 a 3 dias y 6 de 10 a 4-5 dias, con unos 16-25 dias de falsa alarma en casi tres anos. **Una lluvia fuera de las 26 zonas se escapa.**
- **Falsas alarmas con las 26 zonas: todavia no medidas.**
- **Los umbrales (60/80 mm, suelo 0.35, CAPE 800, caudal x2, mar 22 grados) son provisionales y no estan validados.** Los agravantes (suelo, CAPE, caudal, mar) no se han validado como tales: la humedad del suelo sola no mejora la prevision de lluvia (se usa como agravante, no para predecir milimetros).
- **La "realidad" es ERA5** (un reanalisis), que infravalora la lluvia muy local; no son estaciones.
- **Un solo modelo (ECMWF)** y solo datos desde 2024 (unos 10-12 eventos): no se pueden calibrar probabilidades.
- **El caudal de rio no ve ramblas pequenas** (p. ej. el Poyo en 2024): en Valencia no activo ningun agravante. La temperatura del mar y el caudal faltan en algunas zonas o fechas, y entonces no cuentan.

Por todo ello esta pagina **no debe usarse para tomar decisiones de seguridad**.

## Estructura

```
src/dana_alertas/
  configuracion.py   zonas y umbrales (aqui se cambian)
  datos.py           descarga de datos (Open-Meteo)
  riesgo.py          calculo del nivel (sin internet, con pruebas)
  informe.py         crea la pagina HTML
  prevision_hoy.py   programa principal
tests/test_riesgo.py pruebas automaticas
backtests/           comprobaciones con datos pasados
.github/workflows/prevision.yml   ejecucion diaria y publicacion
```

## Usarlo en tu ordenador

```bash
pip install -r requirements.txt
python -m pytest                      # pruebas
python -m src.dana_alertas.prevision_hoy   # genera docs/index.html
python backtests/backtest_antelacion.py    # comprobacion con datos pasados
```

## Publicar en GitHub Pages

En el repositorio: *Settings > Pages > Source: GitHub Actions*. Luego *Actions > Prevision diaria > Run workflow*.

## Ideas para seguir

- Anadir el conjunto de 50 previsiones de TIGGE (ECDS) para dar probabilidades, no solo un valor.
- Validar los agravantes con caudales reales (SAIH) y danos.
- Avisos por WhatsApp solo para nivel ALTO a 48 h.
- Otras zonas (Canarias necesita otro enfoque).

Licencia MIT. Datos: Open-Meteo (CC BY 4.0), ECMWF, ERA5/Copernicus.
