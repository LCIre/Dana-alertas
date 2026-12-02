"""Crea la pagina web (un unico HTML sin dependencias externas, legible en el movil)."""
from html import escape

COLORES = {"SIN AVISO": "#d9ead3", "ATENCION": "#fff2cc", "ALTO": "#f9cb9c", "MUY ALTO": "#ea9999"}


def crear_html(filas: list[dict], actualizado: str) -> str:
    """Una tabla por dia, zonas con aviso primero."""
    orden = list(COLORES)
    partes = []
    for fecha in sorted({f["fecha"] for f in filas}):
        del_dia = [f for f in filas if f["fecha"] == fecha]
        del_dia.sort(key=lambda f: (-orden.index(f["nivel"]), -f["lluvia_24h_mm"]))
        filas_html = ""
        for f in del_dia:
            agravantes = ", ".join(f["agravantes"]) or "-"
            filas_html += (f'<tr style="background:{COLORES[f["nivel"]]}"><td>{escape(f["zona"])}</td>'
                           f'<td>{f["lluvia_24h_mm"]} mm</td><td>{f["nivel"]}</td><td>{escape(agravantes)}</td></tr>')
        partes.append(f"<h2>{escape(fecha)}</h2><table><tr><th>Zona</th><th>Lluvia 24 h</th><th>Nivel</th>"
                      f"<th>Agravantes</th></tr>{filas_html}</table>")
    return f"""<!doctype html><html lang="es"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Dana-alertas</title>
<style>body{{font-family:sans-serif;max-width:760px;margin:auto;padding:8px}}table{{border-collapse:collapse;width:100%}}
td,th{{border:1px solid #ccc;padding:4px;font-size:14px}}</style></head><body>
<h1>Dana-alertas</h1><p><b>Experimento, no es un aviso oficial.</b> Avisos oficiales: AEMET.<br>Actualizado: {escape(actualizado)}</p>
{''.join(partes)}
<p>El nivel sale de la lluvia prevista en 24 h (ATENCION desde 60 mm, ALTO desde 80 mm). Los agravantes
(suelo muy humedo, energia de tormenta, rio con caudal alto, mar caliente) suben un nivel cuando hay dos o mas.</p>
</body></html>"""
