import numpy as np

def falsa_posicion(f, a, b, tolerancia=1e-6, max_iter=100):
    if f(a) * f(b) >= 0:
        return {
            "raiz": None,
            "iteraciones": [],
            "mensaje": "Error: f(a) y f(b) deben tener signos opuestos."
        }

    iteraciones = []
    c_anterior = None

    for i in range(1, max_iter + 1):
        fa, fb = f(a), f(b)
        c = b - fb * (b - a) / (fb - fa)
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


def falsa_posicion_modificada(f, a, b, tolerancia=1e-6, max_iter=100):
    if f(a) * f(b) >= 0:
        return {
            "raiz": None,
            "iteraciones": [],
            "mensaje": "Error: f(a) y f(b) deben tener signos opuestos."
        }

    iteraciones = []
    c_anterior = None
    lado_anterior = 0  # -1 = izquierda, 1 = derecha
    fa, fb = f(a), f(b)

    for i in range(1, max_iter + 1):
        c = b - fb * (b - a) / (fb - fa)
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
                "mensaje": f"Convergió en {i} iteraciones (modificada)."
            }

        if fa * fc < 0:
            b, fb = c, fc
            if lado_anterior == -1:
                fa /= 2  # reducción Illinois
            lado_anterior = -1
        else:
            a, fa = c, fc
            if lado_anterior == 1:
                fb /= 2
            lado_anterior = 1

        c_anterior = c

    return {
        "raiz": c,
        "iteraciones": iteraciones,
        "mensaje": f"Se alcanzó el máximo de iteraciones ({max_iter})."
    }