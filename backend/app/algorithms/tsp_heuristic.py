"""
Heurística para el orden óptimo de visita de puntos (variante de TSP:
camino abierto desde un punto de partida fijo, sin retorno).

El TSP exacto es NP-hard (factorial en el número de puntos), por lo que
para más de ~12-15 productos se vuelve computacionalmente intratable
probar todas las permutaciones. Por eso usamos:

1. Nearest Neighbor: heurística golosa rápida (O(N^2)) que da una
   solución razonable pero no garantiza el óptimo.
2. 2-opt: refina el resultado de Nearest Neighbor eliminando cruces
   en la ruta, acercándose mucho más al óptimo real sin explotar
   el costo computacional.
"""
import random

Matrix = list[list[float]]


def path_length(matrix: Matrix, order: list[int]) -> float:
    """Distancia total de recorrer `order` en secuencia."""
    return sum(matrix[order[i]][order[i + 1]] for i in range(len(order) - 1))


def nearest_neighbor_order(matrix: Matrix, start: int = 0) -> list[int]:
    """
    Construye un orden de visita goloso: desde el punto actual,
    siempre salta al punto no visitado más cercano.
    """
    n = len(matrix)
    visited = {start}
    order = [start]
    current = start

    while len(visited) < n:
        nearest = min(
            (j for j in range(n) if j not in visited),
            key=lambda j: matrix[current][j],
        )
        order.append(nearest)
        visited.add(nearest)
        current = nearest

    return order


def two_opt(matrix: Matrix, order: list[int]) -> list[int]:
    """
    Refina `order` intercambiando segmentos para eliminar cruces,
    manteniendo fijo el punto de partida (order[0]).

    Se repite hasta que ninguna reversión de segmento mejore la distancia
    total (óptimo local de 2-opt).
    """
    best = order[:]
    improved = True

    while improved:
        improved = False
        for i in range(1, len(best) - 1):
            for j in range(i + 1, len(best)):
                if j - i == 1:
                    continue  # segmentos adyacentes: no hay cambio real
                candidate = best[:i] + best[i:j][::-1] + best[j:]
                if path_length(matrix, candidate) < path_length(matrix, best) - 1e-12:
                    best = candidate
                    improved = True

    return best


def solve_tsp(matrix: Matrix, start: int = 0, restarts: int = 10, seed: int = 0) -> list[int]:
    """
    Combina Nearest Neighbor + 2-opt con reinicios aleatorios para acercarse
    al óptimo global. 2-opt puro desde un solo punto de partida es búsqueda
    local y puede quedar atrapado en óptimos locales; probar varios órdenes
    iniciales distintos (uno goloso vía NN, el resto aleatorios) y quedarnos
    con el mejor resultado reduce mucho esa probabilidad.

    Con N pequeño (hasta ~15 productos, según el TRD) esto es barato
    computacionalmente y da resultados muy cercanos o iguales al óptimo real.
    """
    n = len(matrix)
    others = [i for i in range(n) if i != start]
    rng = random.Random(seed)

    best_order = two_opt(matrix, nearest_neighbor_order(matrix, start))
    best_length = path_length(matrix, best_order)

    for _ in range(restarts):
        shuffled = others[:]
        rng.shuffle(shuffled)
        candidate = two_opt(matrix, [start] + shuffled)
        candidate_length = path_length(matrix, candidate)
        if candidate_length < best_length:
            best_length = candidate_length
            best_order = candidate

    return best_order
