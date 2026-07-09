"""
Punto de integración del motor de algoritmos: dado un almacén, un punto
de partida y una lista de productos a recolectar, calcula:

1. La matriz de distancias par-a-par entre todos los puntos de interés
   (usando Dijkstra).
2. El orden óptimo de visita (usando la heurística TSP: NN + 2-opt
   con reinicios).
3. El camino completo celda-por-celda (reconstruyendo cada segmento
   con Dijkstra).

También calcula la distancia "naive" (visitar los productos en el orden
en que fueron solicitados, sin optimizar) para poder mostrar el % de
mejora -- este es el número que justifica el valor del proyecto frente
a un cliente o reclutador.
"""
from dataclasses import dataclass

from app.algorithms.graph import WarehouseGrid, Coord
from app.algorithms.dijkstra import shortest_path, shortest_distance
from app.algorithms.tsp_heuristic import solve_tsp, path_length


@dataclass
class RouteResult:
    full_path: list[Coord]
    visit_order: list[Coord]
    optimized_distance: float
    naive_distance: float
    improvement_pct: float


def compute_route(
    grid: WarehouseGrid,
    start: Coord,
    targets: list[Coord],
    restarts: int = 20,
    seed: int = 0,
) -> RouteResult:
    if not targets:
        raise ValueError("Debe indicarse al menos un producto a recolectar")

    points = [start] + list(targets)
    n = len(points)

    # 1. Matriz de distancias par-a-par (Dijkstra desde cada punto de interés)
    matrix = [[0.0] * n for _ in range(n)]
    for i in range(n):
        for j in range(n):
            if i != j:
                matrix[i][j] = shortest_distance(grid, points[i], points[j])

    # 2. Orden óptimo de visita (heurística TSP)
    optimized_order_idx = solve_tsp(matrix, start=0, restarts=restarts, seed=seed)
    optimized_distance = path_length(matrix, optimized_order_idx)

    # 3. Referencia "naive": visitar en el orden original solicitado
    naive_order_idx = list(range(n))
    naive_distance = path_length(matrix, naive_order_idx)

    improvement_pct = (
        0.0 if naive_distance == 0
        else (naive_distance - optimized_distance) / naive_distance * 100
    )

    # 4. Reconstrucción del camino completo celda-por-celda
    full_path: list[Coord] = [points[optimized_order_idx[0]]]
    for i in range(len(optimized_order_idx) - 1):
        a = points[optimized_order_idx[i]]
        b = points[optimized_order_idx[i + 1]]
        segment = shortest_path(grid, a, b)
        full_path.extend(segment[1:])  # evita duplicar el punto de unión

    visit_order = [points[i] for i in optimized_order_idx]

    return RouteResult(
        full_path=full_path,
        visit_order=visit_order,
        optimized_distance=optimized_distance,
        naive_distance=naive_distance,
        improvement_pct=improvement_pct,
    )
