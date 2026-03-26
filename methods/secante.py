def secante(f, x0, x1, tolerancia=1e-6, max_iter=100):
    iteraciones = []

    for i in range(1, max_iter + 1):
        fx0, fx1 = f(x0), f(x1)

        if abs(fx1 - fx0) < 1e-12:
            return {
                "raiz": None,
                "iteraciones": iteraciones,
                "mensaje": "Error: división por cero. f(x0) y f(x1) son iguales."
            }

        x2 = x1 - fx1 * (x1 - x0) / (fx1 - fx0)
        error = abs((x2 - x1) / x2) * 100 if x2 != 0 else None

        iteraciones.append({
            "iteracion": i,
            "x0": x0,
            "x1": x1,
            "x2": x2,
            "f(x2)": f(x2),
            "error": error
        })

        if error is not None and error < tolerancia:
            return {
                "raiz": x2,
                "iteraciones": iteraciones,
                "mensaje": f"Convergió en {i} iteraciones."
            }

        x0, x1 = x1, x2

    return {
        "raiz": x2,
        "iteraciones": iteraciones,
        "mensaje": f"Se alcanzó el máximo de iteraciones ({max_iter})."
    }