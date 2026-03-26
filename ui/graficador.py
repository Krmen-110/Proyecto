import json
import numpy as np
import os
import tempfile

def generar_html_grafica(f, a, b, iteraciones, titulo=""):
    x_min = a - abs(b - a) * 0.5
    x_max = b + abs(b - a) * 0.5

    x_vals = np.linspace(x_min, x_max, 400).tolist()
    try:
        y_vals = [float(f(xi)) for xi in x_vals]
    except:
        y_vals = [0] * len(x_vals)

    puntos_c  = [it["c"] for it in iteraciones]
    puntos_fc = [float(f(c)) for c in puntos_c]
    raiz      = iteraciones[-1]["c"] if iteraciones else None

    data = json.dumps({
        "x": x_vals, "y": y_vals,
        "cx": puntos_c, "cy": puntos_fc,
        "raiz": raiz, "titulo": titulo
    })

    return f"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<script src="https://cdn.plot.ly/plotly-2.27.0.min.js"></script>
<style>
  * {{ margin:0; padding:0; box-sizing:border-box; }}
  body {{ background:#fff; font-family:sans-serif; }}
  #grafica {{ width:100%; height:420px; }}
</style>
</head>
<body>
<div id="grafica"></div>
<script>
const d = {data};
const trazas = [
  {{ x:d.x, y:d.y, type:'scatter', mode:'lines', name:'f(x)',
     line:{{ color:'#1976D2', width:2.5 }} }},
  {{ x:d.cx, y:d.cy, type:'scatter', mode:'markers', name:'Aproximaciones',
     marker:{{ color:'#FF8F00', size:7 }} }}
];
if (d.raiz !== null) {{
  trazas.push({{ x:[d.raiz], y:[0], type:'scatter', mode:'markers',
    name:'Raíz', marker:{{ color:'#2E7D32', size:12, symbol:'star' }} }});
}}
Plotly.newPlot('grafica', trazas, {{
  title:{{ text:d.titulo, font:{{ size:14 }} }},
  xaxis:{{ title:'x', zeroline:true, zerolinecolor:'#999' }},
  yaxis:{{ title:'f(x)', zeroline:true, zerolinecolor:'#999' }},
  legend:{{ orientation:'h', y:-0.2 }},
  margin:{{ t:40, b:60, l:55, r:20 }},
  plot_bgcolor:'#FAFAFA', paper_bgcolor:'#FFFFFF'
}}, {{responsive:true, displayModeBar:false}});
</script>
</body>
</html>"""


def guardar_html_temp(html: str) -> str:
    """Guarda el HTML en un archivo temporal y retorna la ruta."""
    tmp = tempfile.NamedTemporaryFile(
        delete=False, suffix=".html",
        mode="w", encoding="utf-8"
    )
    tmp.write(html)
    tmp.close()
    return tmp.name

def generar_html_comparacion(f, a, b, x0, nombres, iteraciones_conteo):
    import json
    from methods.biseccion import biseccion
    from methods.falsa_posicion import falsa_posicion, falsa_posicion_modificada
    from methods.newton_raphson import newton_raphson
    from methods.secante import secante
    from sympy import symbols, lambdify
    import numpy as np

    def obtener_errores(res):
        return [it["error"] for it in res["iteraciones"] if it["error"] is not None]

    # derivada numérica simple como fallback
    h = 1e-7
    df = lambda xi: (f(xi + h) - f(xi - h)) / (2 * h)

    COLORES = ["#1976D2", "#FF8F00", "#2E7D32", "#C62828", "#6A1B9A"]
    metodos = [
        ("Bisección",             lambda: biseccion(f, a, b)),
        ("Falsa Posición",        lambda: falsa_posicion(f, a, b)),
        ("Falsa Pos. Modificada", lambda: falsa_posicion_modificada(f, a, b)),
        ("Newton-Raphson",        lambda: newton_raphson(f, df, x0)),
        ("Secante",               lambda: secante(f, x0, x0 + 0.5)),
    ]

    trazas = []
    for idx, (nombre, fn) in enumerate(metodos):
        try:
            errores = obtener_errores(fn())
            if errores:
                trazas.append({
                    "x": list(range(1, len(errores) + 1)),
                    "y": errores,
                    "type": "scatter", "mode": "lines+markers",
                    "name": nombre,
                    "line": {"color": COLORES[idx], "width": 2},
                    "marker": {"size": 5}
                })
        except:
            pass

    data = json.dumps(trazas)

    return f"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<script src="https://cdn.plot.ly/plotly-2.27.0.min.js"></script>
<style>* {{margin:0;padding:0;box-sizing:border-box;}} #g {{width:100%;height:420px;}}</style>
</head>
<body>
<div id="g"></div>
<script>
Plotly.newPlot('g', {data}, {{
  title: {{ text: 'Convergencia: Error % por iteración', font: {{size:14}} }},
  xaxis: {{ title: 'Iteración' }},
  yaxis: {{ title: 'Error %', type: 'log' }},
  legend: {{ orientation: 'h', y: -0.2 }},
  margin: {{ t:50, b:80, l:60, r:20 }},
  plot_bgcolor:'#FAFAFA', paper_bgcolor:'#FFFFFF'
}}, {{responsive:true, displayModeBar:false}});
</script>
</body>
</html>"""