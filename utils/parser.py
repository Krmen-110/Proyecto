import numpy as np
from sympy import sympify, lambdify, symbols, diff, SympifyError

x = symbols('x')

def parsear_funcion(expresion: str):
    """
    Convierte un string como 'x**3 - x - 2' en una función evaluable.
    Retorna (f, expr_sympy) o lanza ValueError si la expresión es inválida.
    """
    try:
        expr = sympify(expresion)
        f = lambdify(x, expr, modules=['numpy'])
        return f, expr
    except SympifyError:
        raise ValueError(f"Expresión inválida: '{expresion}'")

def obtener_derivada(expresion: str):
    """
    Calcula la derivada simbólica de una expresión y la retorna como función.
    """
    try:
        expr = sympify(expresion)
        deriv_expr = diff(expr, x)
        df = lambdify(x, deriv_expr, modules=['numpy'])
        return df, deriv_expr
    except SympifyError:
        raise ValueError(f"No se pudo derivar: '{expresion}'")
    
# ── Historial de funciones ─────────────────────────────────────────────────────
_historial: dict[str, list[str]] = {}

def agregar_al_historial(metodo: str, expresion: str):
    if metodo not in _historial:
        _historial[metodo] = []
    if expresion in _historial[metodo]:
        _historial[metodo].remove(expresion)
    _historial[metodo].insert(0, expresion)
    _historial[metodo] = _historial[metodo][:10]

def obtener_historial(metodo: str) -> list[str]:
    return _historial.get(metodo, [])