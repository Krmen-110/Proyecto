import flet as ft
from ui.layout import (
    vista_biseccion, vista_falsa_posicion,
    vista_newton_raphson, vista_secante,
    vista_comparacion, vista_info
)

def main(page: ft.Page):
    page.title = "Análisis Numérico"
    page.theme_mode = ft.ThemeMode.LIGHT
    page.padding = 0
    page.bgcolor = "#F8F9FA"

    contenido = ft.Column(
        expand=True,
        scroll=ft.ScrollMode.AUTO,
        controls=[
            ft.Text("Selecciona un método del menú lateral.",
                    size=16, color=ft.Colors.GREY_600)
        ]
    )

    def cambiar_vista(clave):
        vistas = {
            "biseccion":           vista_biseccion,
            "falsa_posicion":      vista_falsa_posicion,
            "falsa_posicion_mod":  vista_falsa_posicion,
            "newton_raphson":      vista_newton_raphson,
            "secante":             vista_secante,
            "comparacion":         vista_comparacion,
            "info_biseccion":      lambda: vista_info("biseccion"),
            "info_falsa_posicion": lambda: vista_info("falsa_posicion"),
            "info_newton_raphson": lambda: vista_info("newton_raphson"),
            "info_secante":        lambda: vista_info("secante"),
        }
        if clave in vistas:
            contenido.controls = [vistas[clave]()]
        else:
            contenido.controls = [
                ft.Text("Vista en construcción...",
                        size=16, color=ft.Colors.GREY_400)
            ]
        page.update()

    metodos = [
        ("Bisección",             "biseccion"),
        ("  → Información",       "info_biseccion"),
        ("Falsa Posición",        "falsa_posicion"),
        ("  → Información",       "info_falsa_posicion"),
        ("Falsa Pos. Modificada", "falsa_posicion_mod"),
        ("Newton-Raphson",        "newton_raphson"),
        ("  → Información",       "info_newton_raphson"),
        ("Secante",               "secante"),
        ("  → Información",       "info_secante"),
        ("Comparación",           "comparacion"),
    ]

    def hacer_item(label, clave):
        return ft.ListTile(
            title=ft.Text(label, size=14),
            on_click=lambda e, c=clave: cambiar_vista(c),
            hover_color="#E8F4FD",
            shape=ft.RoundedRectangleBorder(radius=8),
        )

    menu = ft.Container(
        width=220,
        bgcolor="#FFFFFF",
        border=ft.Border(right=ft.BorderSide(1, "#E0E0E0")),
        content=ft.Column(
            expand=True,
            controls=[
                ft.Container(
                    padding=ft.padding.all(20),
                    content=ft.Column(spacing=4, controls=[
                        ft.Text("Análisis", size=18, weight=ft.FontWeight.W_500),
                        ft.Text("Numérico", size=18, weight=ft.FontWeight.W_500,
                                color="#1976D2"),
                    ])
                ),
                ft.Divider(height=1, color="#E0E0E0"),
                ft.Container(
                    padding=ft.padding.symmetric(horizontal=8, vertical=8),
                    content=ft.Column(
                        spacing=2,
                        controls=[hacer_item(l, c) for l, c in metodos]
                    )
                ),
            ]
        )
    )

    area_principal = ft.Container(
        expand=True,
        padding=ft.padding.all(32),
        content=contenido
    )

    page.add(ft.Row(expand=True, spacing=0, controls=[menu, area_principal]))

ft.app(target=main)