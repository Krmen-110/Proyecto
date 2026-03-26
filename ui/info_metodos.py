METODOS_INFO = {
    "biseccion": {
        "nombre": "Método de Bisección",
        "descripcion": (
            "El método de bisección es un algoritmo de búsqueda de raíces que trabaja dividiendo "
            "repetidamente un intervalo a la mitad. Se basa en el Teorema del Valor Intermedio: "
            "si f(a) y f(b) tienen signos opuestos, existe al menos una raíz en [a, b]."
        ),
        "requisitos": [
            "f(x) debe ser continua en [a, b]",
            "f(a) · f(b) < 0  (cambio de signo en el intervalo)",
            "Definir tolerancia o máximo de iteraciones",
        ],
        "ventajas": [
            "Siempre converge si se cumplen los requisitos",
            "Simple de implementar y entender",
            "No requiere derivadas",
        ],
        "limitaciones": [
            "Convergencia lenta — lineal (≈ 1 bit de precisión por iteración)",
            "Requiere un intervalo inicial con cambio de signo",
            "No detecta raíces de multiplicidad par (sin cambio de signo)",
        ],
        "pseudocodigo": """\
FUNCIÓN bisección(f, a, b, tol, max_iter):
  SI f(a) · f(b) ≥ 0 ENTONCES
    RETORNAR error: "No hay cambio de signo"
  FIN SI

  PARA i = 1 HASTA max_iter HACER
    c ← (a + b) / 2
    SI f(a) · f(c) < 0 ENTONCES
      b ← c
    SINO
      a ← c
    FIN SI

    error ← |c - c_anterior| / |c| × 100
    SI error < tol ENTONCES
      RETORNAR c
    FIN SI
  FIN PARA

  RETORNAR c  ← última aproximación
FIN FUNCIÓN"""
    },

    "falsa_posicion": {
        "nombre": "Método de Falsa Posición (Regula Falsi)",
        "descripcion": (
            "La falsa posición mejora la bisección usando una línea secante entre (a, f(a)) y "
            "(b, f(b)) para estimar la raíz. El punto donde esa línea cruza el eje x es la nueva "
            "aproximación. La variante modificada (Illinois) corrige el estancamiento dividiendo "
            "f(a) o f(b) a la mitad cuando el mismo extremo se repite."
        ),
        "requisitos": [
            "f(x) debe ser continua en [a, b]",
            "f(a) · f(b) < 0  (cambio de signo)",
            "Para la variante modificada, mismos requisitos",
        ],
        "ventajas": [
            "Generalmente converge más rápido que bisección",
            "Siempre mantiene la raíz dentro del intervalo",
            "La variante modificada evita convergencia lenta",
        ],
        "limitaciones": [
            "Puede ser lento si la función es muy curva",
            "Un extremo puede quedar fijo muchas iteraciones (versión estándar)",
            "Requiere intervalo con cambio de signo",
        ],
        "pseudocodigo": """\
FUNCIÓN falsa_posición(f, a, b, tol, max_iter):
  SI f(a) · f(b) ≥ 0 ENTONCES
    RETORNAR error
  FIN SI

  PARA i = 1 HASTA max_iter HACER
    c ← b - f(b) · (b - a) / (f(b) - f(a))

    SI f(a) · f(c) < 0 ENTONCES
      b ← c
    SINO
      a ← c
    FIN SI

    error ← |c - c_anterior| / |c| × 100
    SI error < tol ENTONCES
      RETORNAR c
    FIN SI
  FIN PARA
FIN FUNCIÓN

── Variante Modificada (Illinois) ──
  SI el mismo extremo se repitió:
    dividir f(extremo_fijo) entre 2"""
    },

    "newton_raphson": {
        "nombre": "Método de Newton-Raphson",
        "descripcion": (
            "Newton-Raphson usa la tangente a la curva en el punto actual para proyectar la "
            "siguiente aproximación. Es el método más rápido de los clásicos — convergencia "
            "cuadrática — pero requiere conocer (o calcular) la derivada f'(x) y un buen "
            "punto inicial x₀ cercano a la raíz."
        ),
        "requisitos": [
            "f(x) diferenciable en el intervalo de interés",
            "f'(x) ≠ 0 en las aproximaciones",
            "Punto inicial x₀ razonablemente cercano a la raíz",
        ],
        "ventajas": [
            "Convergencia cuadrática — muy rápido cerca de la raíz",
            "Pocas iteraciones comparado con métodos de intervalo",
            "La derivada se puede calcular automáticamente (sympy)",
        ],
        "limitaciones": [
            "Puede diverger con mal punto inicial",
            "Falla si f'(x) = 0 en alguna iteración",
            "No garantiza convergencia global",
        ],
        "pseudocodigo": """\
FUNCIÓN newton_raphson(f, f', x₀, tol, max_iter):
  x ← x₀

  PARA i = 1 HASTA max_iter HACER
    SI f'(x) = 0 ENTONCES
      RETORNAR error: "Derivada cero"
    FIN SI

    x_nuevo ← x - f(x) / f'(x)

    error ← |x_nuevo - x| / |x_nuevo| × 100
    SI error < tol ENTONCES
      RETORNAR x_nuevo
    FIN SI

    x ← x_nuevo
  FIN PARA

  RETORNAR x
FIN FUNCIÓN"""
    },

    "secante": {
        "nombre": "Método de la Secante",
        "descripcion": (
            "El método de la secante aproxima f'(x) usando dos puntos anteriores en lugar de "
            "calcular la derivada analíticamente. Es casi tan rápido como Newton-Raphson "
            "(convergencia de orden ≈ 1.618, la razón áurea) y no requiere derivadas."
        ),
        "requisitos": [
            "Dos puntos iniciales x₀ y x₁ (no necesitan cambio de signo)",
            "f(x₁) ≠ f(x₀) para evitar división por cero",
            "Puntos iniciales razonablemente cercanos a la raíz",
        ],
        "ventajas": [
            "No requiere derivada analítica",
            "Convergencia superlineal (orden ≈ 1.618)",
            "Más flexible en la elección de puntos iniciales",
        ],
        "limitaciones": [
            "Puede diverger con malos puntos iniciales",
            "No garantiza que la raíz esté entre x₀ y x₁",
            "Menos robusto que los métodos de intervalo",
        ],
        "pseudocodigo": """\
FUNCIÓN secante(f, x₀, x₁, tol, max_iter):
  PARA i = 1 HASTA max_iter HACER
    SI |f(x₁) - f(x₀)| < ε ENTONCES
      RETORNAR error: "División por cero"
    FIN SI

    x₂ ← x₁ - f(x₁) · (x₁ - x₀) / (f(x₁) - f(x₀))

    error ← |x₂ - x₁| / |x₂| × 100
    SI error < tol ENTONCES
      RETORNAR x₂
    FIN SI

    x₀ ← x₁
    x₁ ← x₂
  FIN PARA

  RETORNAR x₂
FIN FUNCIÓN"""
    },
}