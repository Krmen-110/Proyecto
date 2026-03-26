import numpy as np

def biseccion(f, a, b, tolerancia=1e-6, max_iter=100):
    """
    Método de Bisección para encontrar raíces de f(x) = 0.
    
    Parámetros:
        f         : función evaluable
        a, b      : extremos del intervalo [a, b]
        tolerancia: criterio de parada por error relativo
        max_iter  : máximo de iteraciones permitidas
    
    Retorna:
        dict con 'raiz', 'iteraciones' (lista de pasos) y 'mensaje'
    """
    if f(a) * f(b) >= 0:
        return {
            "raiz": None,
            "iteraciones": [],
            "mensaje": "Error: f(a) y f(b) deben tener signos opuestos."
        }

    iteraciones = []
    c_anterior = None

    for i in range(1, max_iter + 1):
        c = (a + b) / 2
        fc = f(c)

        error = abs((c - c_anterior) / c) * 100 if c_anterior is not None and c != 0 else None

        iteraciones.append({
            "iteracion": i,
            "a": a,
            "b": b,
            "c": c,
            "f(c)": fc,
            "error": error
        })

        if (error is not None and error < tolerancia) or abs(fc) < 1e-12:
            return {
                "raiz": c,
                "iteraciones": iteraciones,
                "mensaje": f"Convergió en {i} iteraciones."
            }

        if f(a) * fc < 0:
            b = c
        else:
            a = c

        c_anterior = c

    return {
        "raiz": c,
        "iteraciones": iteraciones,
        "mensaje": f"Se alcanzó el máximo de iteraciones ({max_iter})."
    }