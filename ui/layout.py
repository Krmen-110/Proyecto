import flet as ft
import os, sys
from methods.biseccion import biseccion
from methods.falsa_posicion import falsa_posicion, falsa_posicion_modificada
from methods.newton_raphson import newton_raphson
from methods.secante import secante
from utils.parser import parsear_funcion, obtener_derivada
from ui.graficador import generar_html_grafica, guardar_html_temp, generar_html_comparacion
from ui.info_metodos import METODOS_INFO


def abrir_html(ruta):
    if sys.platform == "win32":
        os.startfile(ruta)
    elif sys.platform == "darwin":
        os.system(f"open '{ruta}'")
    else:
        os.system(f"xdg-open '{ruta}'")


def btn_ver_grafica():
    return ft.ElevatedButton(
        "Ver gráfica en navegador",
        icon=ft.Icons.SHOW_CHART,
        style=ft.ButtonStyle(
            bgcolor="#43A047", color="#FFFFFF",
            shape=ft.RoundedRectangleBorder(radius=8)
        )
    )


def tabla_desde_iteraciones(columnas: list, filas: list):
    return ft.DataTable(
        columns=[ft.DataColumn(ft.Text(c, weight=ft.FontWeight.W_500)) for c in columnas],
        rows=[
            ft.DataRow(cells=[ft.DataCell(ft.Text(str(v))) for v in fila])
            for fila in filas
        ],
        border=ft.border.all(1, "#E0E0E0"),
        border_radius=8,
        heading_row_color="#F0F4FF",
        data_row_min_height=36,
    )


# ── BISECCIÓN ──────────────────────────────────────────────────────────────────
def vista_biseccion():
    campo_funcion = ft.TextField(label="f(x)", hint_text="Ej: x**3 - x - 2", border_radius=8, expand=True)
    campo_a       = ft.TextField(label="a",    hint_text="1",   border_radius=8, width=120)
    campo_b       = ft.TextField(label="b",    hint_text="2",   border_radius=8, width=120)
    campo_tol     = ft.TextField(label="Tolerancia", value="1e-6", border_radius=8, width=140)
    campo_iter    = ft.TextField(label="Máx. iteraciones", value="100", border_radius=8, width=150)

    texto_resultado = ft.Text("", size=14, color="#1976D2", weight=ft.FontWeight.W_500)
    texto_mensaje   = ft.Text("", size=13, color=ft.Colors.GREY_600)
    tabla_container = ft.Column(scroll=ft.ScrollMode.AUTO, height=260, spacing=0)
    btn_grafica     = btn_ver_grafica()

    def calcular(e):
        texto_resultado.value = ""
        texto_mensaje.value   = ""
        tabla_container.controls.clear()
        try:
            f, _ = parsear_funcion(campo_funcion.value.strip())
            a, b  = float(campo_a.value), float(campo_b.value)
            tol   = float(campo_tol.value)
            imax  = int(campo_iter.value)
        except Exception as ex:
            texto_mensaje.value = f"Error en los datos: {ex}"
            texto_mensaje.color = ft.Colors.RED_600
            texto_mensaje.update()
            return

        res = biseccion(f, a, b, tolerancia=tol, max_iter=imax)
        if res["raiz"] is None:
            texto_mensaje.value = res["mensaje"]
            texto_mensaje.color = ft.Colors.RED_600
            texto_mensaje.update()
            return

        texto_resultado.value = f"Raíz ≈ {res['raiz']:.10f}"
        texto_mensaje.value   = res["mensaje"]
        texto_mensaje.color   = ft.Colors.GREY_600

        filas = [
            [it["iteracion"], f"{it['a']:.6f}", f"{it['b']:.6f}",
             f"{it['c']:.6f}", f"{it['f(c)']:.6f}",
             f"{it['error']:.6f}%" if it["error"] is not None else "---"]
            for it in res["iteraciones"]
        ]
        tabla_container.controls.append(
            tabla_desde_iteraciones(["Iter","a","b","c","f(c)","Error %"], filas)
        )

        html = generar_html_grafica(f, a, b, res["iteraciones"], "Bisección")
        ruta = guardar_html_temp(html)
        btn_grafica.on_click = lambda e: abrir_html(ruta)

        texto_resultado.update(); texto_mensaje.update()
        tabla_container.update(); btn_grafica.update()

    btn_calc = ft.ElevatedButton(
        "Calcular", icon=ft.Icons.PLAY_ARROW, on_click=calcular,
        style=ft.ButtonStyle(bgcolor="#1976D2", color="#FFFFFF",
                             shape=ft.RoundedRectangleBorder(radius=8))
    )

    return ft.Column(scroll=ft.ScrollMode.AUTO, spacing=20, controls=[
        ft.Text("Bisección", size=24, weight=ft.FontWeight.W_500),
        ft.Text("Divide el intervalo [a, b] a la mitad en cada iteración hasta converger.",
                size=13, color=ft.Colors.GREY_600),
        ft.Card(elevation=1, content=ft.Container(padding=20, content=ft.Column(spacing=14, controls=[
            ft.Row([campo_funcion]),
            ft.Row([campo_a, campo_b, campo_tol, campo_iter], spacing=10),
            ft.Row([btn_calc, texto_resultado, texto_mensaje], spacing=16),
        ]))),
        ft.Text("Tabla de iteraciones", size=15, weight=ft.FontWeight.W_500),
        tabla_container,
        ft.Text("Gráfica", size=15, weight=ft.FontWeight.W_500),
        btn_grafica,
    ])


# ── FALSA POSICIÓN ─────────────────────────────────────────────────────────────
def vista_falsa_posicion():
    campo_funcion = ft.TextField(label="f(x)", hint_text="Ej: x**3 - x - 2", border_radius=8, expand=True)
    campo_a       = ft.TextField(label="a", hint_text="1", border_radius=8, width=120)
    campo_b       = ft.TextField(label="b", hint_text="2", border_radius=8, width=120)
    campo_tol     = ft.TextField(label="Tolerancia", value="1e-6", border_radius=8, width=140)
    campo_iter    = ft.TextField(label="Máx. iteraciones", value="100", border_radius=8, width=150)
    modo          = ft.Dropdown(
        label="Variante", width=200, border_radius=8,
        value="estandar",
        options=[
            ft.dropdown.Option("estandar",   "Estándar"),
            ft.dropdown.Option("modificada", "Modificada"),
        ]
    )

    texto_resultado = ft.Text("", size=14, color="#1976D2", weight=ft.FontWeight.W_500)
    texto_mensaje   = ft.Text("", size=13, color=ft.Colors.GREY_600)
    tabla_container = ft.Column(scroll=ft.ScrollMode.AUTO, height=260, spacing=0)
    btn_grafica     = btn_ver_grafica()

    def calcular(e):
        texto_resultado.value = ""
        texto_mensaje.value   = ""
        tabla_container.controls.clear()
        try:
            f, _ = parsear_funcion(campo_funcion.value.strip())
            a, b  = float(campo_a.value), float(campo_b.value)
            tol   = float(campo_tol.value)
            imax  = int(campo_iter.value)
        except Exception as ex:
            texto_mensaje.value = f"Error en los datos: {ex}"
            texto_mensaje.color = ft.Colors.RED_600
            texto_mensaje.update()
            return

        fn  = falsa_posicion_modificada if modo.value == "modificada" else falsa_posicion
        res = fn(f, a, b, tolerancia=tol, max_iter=imax)

        if res["raiz"] is None:
            texto_mensaje.value = res["mensaje"]
            texto_mensaje.color = ft.Colors.RED_600
            texto_mensaje.update()
            return

        texto_resultado.value = f"Raíz ≈ {res['raiz']:.10f}"
        texto_mensaje.value   = res["mensaje"]
        texto_mensaje.color   = ft.Colors.GREY_600

        filas = [
            [it["iteracion"], f"{it['a']:.6f}", f"{it['b']:.6f}",
             f"{it['c']:.6f}", f"{it['f(c)']:.6f}",
             f"{it['error']:.6f}%" if it["error"] is not None else "---"]
            for it in res["iteraciones"]
        ]
        tabla_container.controls.append(
            tabla_desde_iteraciones(["Iter","a","b","c","f(c)","Error %"], filas)
        )

        titulo = "Falsa Posición Modificada" if modo.value == "modificada" else "Falsa Posición"
        html   = generar_html_grafica(f, a, b, res["iteraciones"], titulo)
        ruta   = guardar_html_temp(html)
        btn_grafica.on_click = lambda e: abrir_html(ruta)

        texto_resultado.update(); texto_mensaje.update()
        tabla_container.update(); btn_grafica.update()

    btn_calc = ft.ElevatedButton(
        "Calcular", icon=ft.Icons.PLAY_ARROW, on_click=calcular,
        style=ft.ButtonStyle(bgcolor="#1976D2", color="#FFFFFF",
                             shape=ft.RoundedRectangleBorder(radius=8))
    )

    return ft.Column(scroll=ft.ScrollMode.AUTO, spacing=20, controls=[
        ft.Text("Falsa Posición", size=24, weight=ft.FontWeight.W_500),
        ft.Text("Mejora la bisección usando una línea secante para estimar la raíz.",
                size=13, color=ft.Colors.GREY_600),
        ft.Card(elevation=1, content=ft.Container(padding=20, content=ft.Column(spacing=14, controls=[
            ft.Row([campo_funcion]),
            ft.Row([campo_a, campo_b, campo_tol, campo_iter, modo], spacing=10),
            ft.Row([btn_calc, texto_resultado, texto_mensaje], spacing=16),
        ]))),
        ft.Text("Tabla de iteraciones", size=15, weight=ft.FontWeight.W_500),
        tabla_container,
        ft.Text("Gráfica", size=15, weight=ft.FontWeight.W_500),
        btn_grafica,
    ])


# ── NEWTON-RAPHSON ─────────────────────────────────────────────────────────────
def vista_newton_raphson():
    campo_funcion  = ft.TextField(label="f(x)",  hint_text="Ej: x**3 - x - 2", border_radius=8, expand=True)
    campo_derivada = ft.TextField(label="f'(x) (opcional — se calcula automáticamente)",
                                  hint_text="Ej: 3*x**2 - 1", border_radius=8, expand=True)
    campo_x0       = ft.TextField(label="x₀",    hint_text="1.5", border_radius=8, width=120)
    campo_tol      = ft.TextField(label="Tolerancia", value="1e-6", border_radius=8, width=140)
    campo_iter     = ft.TextField(label="Máx. iteraciones", value="100", border_radius=8, width=150)

    texto_resultado = ft.Text("", size=14, color="#1976D2", weight=ft.FontWeight.W_500)
    texto_mensaje   = ft.Text("", size=13, color=ft.Colors.GREY_600)
    tabla_container = ft.Column(scroll=ft.ScrollMode.AUTO, height=260, spacing=0)
    btn_grafica     = btn_ver_grafica()

    def calcular(e):
        texto_resultado.value = ""
        texto_mensaje.value   = ""
        tabla_container.controls.clear()
        try:
            f, _  = parsear_funcion(campo_funcion.value.strip())
            x0    = float(campo_x0.value)
            tol   = float(campo_tol.value)
            imax  = int(campo_iter.value)
            deriv = campo_derivada.value.strip()
            if deriv:
                df, _ = parsear_funcion(deriv)
            else:
                df, _ = obtener_derivada(campo_funcion.value.strip())
        except Exception as ex:
            texto_mensaje.value = f"Error en los datos: {ex}"
            texto_mensaje.color = ft.Colors.RED_600
            texto_mensaje.update()
            return

        res = newton_raphson(f, df, x0, tolerancia=tol, max_iter=imax)

        if res["raiz"] is None:
            texto_mensaje.value = res["mensaje"]
            texto_mensaje.color = ft.Colors.RED_600
            texto_mensaje.update()
            return

        texto_resultado.value = f"Raíz ≈ {res['raiz']:.10f}"
        texto_mensaje.value   = res["mensaje"]
        texto_mensaje.color   = ft.Colors.GREY_600

        filas = []
        for it in res["iteraciones"]:
            dfx_key   = "f'(x)"
            error_str = f"{it['error']:.6f}%" if it["error"] is not None else "---"
            filas.append([
                it["iteracion"],
                f"{it['x']:.6f}",
                f"{it['f(x)']:.6f}",
                f"{it[dfx_key]:.6f}",
                f"{it['x_nuevo']:.6f}",
                error_str
            ])

        tabla_container.controls.append(
            tabla_desde_iteraciones(["Iter","x","f(x)","f'(x)","x nuevo","Error %"], filas)
        )

        a_graf = x0 - 2
        b_graf = x0 + 2
        iters_adaptados = [{"c": it["x_nuevo"]} for it in res["iteraciones"]]
        html  = generar_html_grafica(f, a_graf, b_graf, iters_adaptados, "Newton-Raphson")
        ruta  = guardar_html_temp(html)
        btn_grafica.on_click = lambda e: abrir_html(ruta)

        texto_resultado.update(); texto_mensaje.update()
        tabla_container.update(); btn_grafica.update()

    btn_calc = ft.ElevatedButton(
        "Calcular", icon=ft.Icons.PLAY_ARROW, on_click=calcular,
        style=ft.ButtonStyle(bgcolor="#1976D2", color="#FFFFFF",
                             shape=ft.RoundedRectangleBorder(radius=8))
    )

    return ft.Column(scroll=ft.ScrollMode.AUTO, spacing=20, controls=[
        ft.Text("Newton-Raphson", size=24, weight=ft.FontWeight.W_500),
        ft.Text("Usa la tangente de la curva para aproximarse a la raíz rápidamente.",
                size=13, color=ft.Colors.GREY_600),
        ft.Card(elevation=1, content=ft.Container(padding=20, content=ft.Column(spacing=14, controls=[
            ft.Row([campo_funcion]),
            ft.Row([campo_derivada]),
            ft.Row([campo_x0, campo_tol, campo_iter], spacing=10),
            ft.Row([btn_calc, texto_resultado, texto_mensaje], spacing=16),
        ]))),
        ft.Text("Tabla de iteraciones", size=15, weight=ft.FontWeight.W_500),
        tabla_container,
        ft.Text("Gráfica", size=15, weight=ft.FontWeight.W_500),
        btn_grafica,
    ])


# ── SECANTE ────────────────────────────────────────────────────────────────────
def vista_secante():
    campo_funcion = ft.TextField(label="f(x)", hint_text="Ej: x**3 - x - 2", border_radius=8, expand=True)
    campo_x0      = ft.TextField(label="x₀", hint_text="1",   border_radius=8, width=120)
    campo_x1      = ft.TextField(label="x₁", hint_text="2",   border_radius=8, width=120)
    campo_tol     = ft.TextField(label="Tolerancia", value="1e-6", border_radius=8, width=140)
    campo_iter    = ft.TextField(label="Máx. iteraciones", value="100", border_radius=8, width=150)

    texto_resultado = ft.Text("", size=14, color="#1976D2", weight=ft.FontWeight.W_500)
    texto_mensaje   = ft.Text("", size=13, color=ft.Colors.GREY_600)
    tabla_container = ft.Column(scroll=ft.ScrollMode.AUTO, height=260, spacing=0)
    btn_grafica     = btn_ver_grafica()

    def calcular(e):
        texto_resultado.value = ""
        texto_mensaje.value   = ""
        tabla_container.controls.clear()
        try:
            f, _ = parsear_funcion(campo_funcion.value.strip())
            x0    = float(campo_x0.value)
            x1    = float(campo_x1.value)
            tol   = float(campo_tol.value)
            imax  = int(campo_iter.value)
        except Exception as ex:
            texto_mensaje.value = f"Error en los datos: {ex}"
            texto_mensaje.color = ft.Colors.RED_600
            texto_mensaje.update()
            return

        res = secante(f, x0, x1, tolerancia=tol, max_iter=imax)

        if res["raiz"] is None:
            texto_mensaje.value = res["mensaje"]
            texto_mensaje.color = ft.Colors.RED_600
            texto_mensaje.update()
            return

        texto_resultado.value = f"Raíz ≈ {res['raiz']:.10f}"
        texto_mensaje.value   = res["mensaje"]
        texto_mensaje.color   = ft.Colors.GREY_600

        filas = [
            [it["iteracion"], f"{it['x0']:.6f}", f"{it['x1']:.6f}",
             f"{it['x2']:.6f}", f"{it['f(x2)']:.6f}",
             f"{it['error']:.6f}%" if it["error"] is not None else "---"]
            for it in res["iteraciones"]
        ]
        tabla_container.controls.append(
            tabla_desde_iteraciones(["Iter","x0","x1","x2","f(x2)","Error %"], filas)
        )

        a_graf = min(x0, x1) - 1
        b_graf = max(x0, x1) + 1
        iters_adaptados = [{"c": it["x2"]} for it in res["iteraciones"]]
        html  = generar_html_grafica(f, a_graf, b_graf, iters_adaptados, "Secante")
        ruta  = guardar_html_temp(html)
        btn_grafica.on_click = lambda e: abrir_html(ruta)

        texto_resultado.update(); texto_mensaje.update()
        tabla_container.update(); btn_grafica.update()

    btn_calc = ft.ElevatedButton(
        "Calcular", icon=ft.Icons.PLAY_ARROW, on_click=calcular,
        style=ft.ButtonStyle(bgcolor="#1976D2", color="#FFFFFF",
                             shape=ft.RoundedRectangleBorder(radius=8))
    )

    return ft.Column(scroll=ft.ScrollMode.AUTO, spacing=20, controls=[
        ft.Text("Secante", size=24, weight=ft.FontWeight.W_500),
        ft.Text("Aproxima la derivada usando dos puntos — no requiere calcular f'(x).",
                size=13, color=ft.Colors.GREY_600),
        ft.Card(elevation=1, content=ft.Container(padding=20, content=ft.Column(spacing=14, controls=[
            ft.Row([campo_funcion]),
            ft.Row([campo_x0, campo_x1, campo_tol, campo_iter], spacing=10),
            ft.Row([btn_calc, texto_resultado, texto_mensaje], spacing=16),
        ]))),
        ft.Text("Tabla de iteraciones", size=15, weight=ft.FontWeight.W_500),
        tabla_container,
        ft.Text("Gráfica", size=15, weight=ft.FontWeight.W_500),
        btn_grafica,
    ])


# ── COMPARACIÓN ────────────────────────────────────────────────────────────────
def vista_comparacion():
    campo_funcion = ft.TextField(label="f(x)", hint_text="Ej: x**3 - x - 2", border_radius=8, expand=True)
    campo_a       = ft.TextField(label="a",  hint_text="1", border_radius=8, width=120)
    campo_b       = ft.TextField(label="b",  hint_text="2", border_radius=8, width=120)
    campo_x0      = ft.TextField(label="x₀ (Newton/Secante)", hint_text="1.5", border_radius=8, width=200)
    campo_tol     = ft.TextField(label="Tolerancia", value="1e-6", border_radius=8, width=140)
    campo_iter    = ft.TextField(label="Máx. iteraciones", value="100", border_radius=8, width=150)

    texto_mensaje   = ft.Text("", size=13, color=ft.Colors.GREY_600)
    tabla_container = ft.Column(scroll=ft.ScrollMode.AUTO, height=220, spacing=0)
    btn_grafica     = btn_ver_grafica()
    btn_grafica.visible = False

    def calcular(e):
        texto_mensaje.value = ""
        tabla_container.controls.clear()
        btn_grafica.visible = False

        try:
            f, _  = parsear_funcion(campo_funcion.value.strip())
            df, _ = obtener_derivada(campo_funcion.value.strip())
            a     = float(campo_a.value)
            b     = float(campo_b.value)
            x0    = float(campo_x0.value) if campo_x0.value.strip() else (a + b) / 2
            tol   = float(campo_tol.value)
            imax  = int(campo_iter.value)
        except Exception as ex:
            texto_mensaje.value = f"Error en los datos: {ex}"
            texto_mensaje.color = ft.Colors.RED_600
            texto_mensaje.update()
            return

        resultados = []
        metodos_intervalo = [
            ("Bisección",             lambda: biseccion(f, a, b, tol, imax)),
            ("Falsa Posición",        lambda: falsa_posicion(f, a, b, tol, imax)),
            ("Falsa Pos. Modificada", lambda: falsa_posicion_modificada(f, a, b, tol, imax)),
        ]
        metodos_punto = [
            ("Newton-Raphson", lambda: newton_raphson(f, df, x0, tol, imax)),
            ("Secante",        lambda: secante(f, x0, x0 + 0.5, tol, imax)),
        ]

        for nombre, fn in metodos_intervalo + metodos_punto:
            try:
                res   = fn()
                raiz  = f"{res['raiz']:.8f}" if res["raiz"] is not None else "—"
                iters = len(res["iteraciones"])
                msg   = res["mensaje"]
            except Exception as ex:
                raiz, iters, msg = "—", "—", str(ex)
            resultados.append((nombre, raiz, iters, msg))

        convergidos = [(n, r, i, m) for n, r, i, m in resultados if isinstance(i, int)]
        no_conv     = [(n, r, i, m) for n, r, i, m in resultados if not isinstance(i, int)]
        convergidos.sort(key=lambda x: x[2])
        resultados  = convergidos + no_conv

        filas_tabla = []
        for idx, (nombre, raiz, iters, msg) in enumerate(resultados):
            medalla = ["🥇", "🥈", "🥉"][idx] if idx < 3 and isinstance(iters, int) else ""
            filas_tabla.append([f"{medalla} {nombre}", raiz, str(iters), msg])

        tabla_container.controls.append(
            tabla_desde_iteraciones(["Método","Raíz","Iteraciones","Estado"], filas_tabla)
        )

        html = generar_html_comparacion(f, a, b, x0,
            [r[0] for r in resultados],
            [r[2] for r in resultados]
        )
        ruta = guardar_html_temp(html)
        btn_grafica.on_click = lambda e: abrir_html(ruta)
        btn_grafica.visible  = True

        texto_mensaje.value = f"{len(convergidos)} de {len(resultados)} métodos convergieron."
        texto_mensaje.color = ft.Colors.GREY_600
        texto_mensaje.update()
        tabla_container.update()
        btn_grafica.update()

    btn_calc = ft.ElevatedButton(
        "Comparar todos", icon=ft.Icons.COMPARE_ARROWS, on_click=calcular,
        style=ft.ButtonStyle(bgcolor="#6A1B9A", color="#FFFFFF",
                             shape=ft.RoundedRectangleBorder(radius=8))
    )

    return ft.Column(scroll=ft.ScrollMode.AUTO, spacing=20, controls=[
        ft.Text("Comparación de Métodos", size=24, weight=ft.FontWeight.W_500),
        ft.Text("Ejecuta todos los métodos con la misma función y compara cuál converge más rápido.",
                size=13, color=ft.Colors.GREY_600),
        ft.Card(elevation=1, content=ft.Container(padding=20, content=ft.Column(spacing=14, controls=[
            ft.Row([campo_funcion]),
            ft.Row([campo_a, campo_b, campo_x0, campo_tol, campo_iter], spacing=10),
            ft.Row([btn_calc, texto_mensaje], spacing=16),
        ]))),
        ft.Text("Resultados", size=15, weight=ft.FontWeight.W_500),
        tabla_container,
        ft.Text("Gráfica de convergencia", size=15, weight=ft.FontWeight.W_500),
        btn_grafica,
    ])


# ── INFORMACIÓN ────────────────────────────────────────────────────────────────
def vista_info(clave: str):
    info = METODOS_INFO.get(clave)
    if not info:
        return ft.Text("Sin información disponible.", color=ft.Colors.GREY_400)

    def seccion(titulo, contenido, es_codigo=False):
        if es_codigo:
            cuerpo = ft.Container(
                bgcolor="#1E1E1E",
                border_radius=8,
                padding=16,
                content=ft.Text(
                    contenido,
                    font_family="monospace",
                    size=13,
                    color="#D4D4D4",
                    selectable=True,
                )
            )
        else:
            cuerpo = ft.Column(spacing=6, controls=[
                ft.Row([
                    ft.Container(
                        width=6, height=6,
                        border_radius=3,
                        bgcolor="#1976D2",
                        margin=ft.margin.only(top=5)
                    ),
                    ft.Text(item, size=13, color=ft.Colors.GREY_700, expand=True)
                ], spacing=10, vertical_alignment=ft.CrossAxisAlignment.START)
                for item in contenido
            ])

        return ft.Column(spacing=8, controls=[
            ft.Text(titulo, size=14, weight=ft.FontWeight.W_500),
            cuerpo,
        ])

    return ft.Column(
        scroll=ft.ScrollMode.AUTO,
        spacing=24,
        controls=[
            ft.Text(info["nombre"], size=24, weight=ft.FontWeight.W_500),
            ft.Text(info["descripcion"], size=13,
                    color=ft.Colors.GREY_600, selectable=True),
            ft.Divider(color="#E0E0E0"),
            seccion("Requisitos",   info["requisitos"]),
            seccion("Ventajas",     info["ventajas"]),
            seccion("Limitaciones", info["limitaciones"]),
            ft.Divider(color="#E0E0E0"),
            seccion("Pseudocódigo", info["pseudocodigo"], es_codigo=True),
        ]
    )