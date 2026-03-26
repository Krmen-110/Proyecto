from methods.biseccion import biseccion
from methods.falsa_posicion import falsa_posicion, falsa_posicion_modificada
from methods.newton_raphson import newton_raphson
from methods.secante import secante
from utils.parser import parsear_funcion, obtener_derivada

expresion = "x**3 - x - 2"
f, _ = parsear_funcion(expresion)
df, _ = obtener_derivada(expresion)

metodos = [
    ("Bisección",              biseccion(f, 1, 2)),
    ("Falsa Posición",         falsa_posicion(f, 1, 2)),
    ("Falsa Pos. Modificada",  falsa_posicion_modificada(f, 1, 2)),
    ("Newton-Raphson",         newton_raphson(f, df, 1.5)),
    ("Secante",                secante(f, 1, 2)),
]

print(f"{'Método':<25} {'Raíz':>14} {'Iteraciones':>12} {'Mensaje'}")
print("-" * 75)
for nombre, res in metodos:
    raiz = f"{res['raiz']:.8f}" if res['raiz'] is not None else "None"
    iters = len(res['iteraciones'])
    print(f"{nombre:<25} {raiz:>14} {iters:>12}     {res['mensaje']}")