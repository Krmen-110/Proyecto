def newton_raphson(f, df, x0, tolerancia=1e-6, max_iter=100):
    iteraciones = []
    x_anterior = None

    x = x0
    for i in range(1, max_iter + 1):
        fx = f(x)
        dfx = df(x)

        if abs(dfx) < 1e-12:
            return {
                "raiz": None,
                "iteraciones": iteraciones,
                "mensaje": "Error: derivada cero. El método no puede continuar."
            }

        x_nuevo = x - fx / dfx
        error = abs((x_nuevo - x) / x_nuevo) * 100 if x_nuevo != 0 else None

        iteraciones.append({
            "iteracion": i,
            "x": x,
            "f(x)": fx,
            "f'(x)": dfx,
            "x_nuevo": x_nuevo,
            "error": error
        })

        if error is not None and error < tolerancia:
            return {
                "raiz": x_nuevo,
                "iteraciones": iteraciones,
                "mensaje": f"Convergió en {i} iteraciones."
            }

        x = x_nuevo

    return {
        "raiz": x,
        "iteraciones": iteraciones,
        "mensaje": f"Se alcanzó el máximo de iteraciones ({max_iter})."
    }