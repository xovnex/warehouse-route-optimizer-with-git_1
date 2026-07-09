"""
Dijkstra implementado desde cero (usando heapq) sobre un WarehouseGrid.

Complejidad: O((V + E) log V) con heap binario.
Todas las aristas tienen peso 1 (grid uniforme), pero la implementación
no asume esto explícitamente para poder extenderse a pesos variables
en el futuro (ej. pasillos más lentos, zonas de alta congestión).
"""
import heapq
from app.algorithms.graph import WarehouseGrid, Coord


def _dijkstra_from_source(grid: WarehouseGrid, source: Coord) -> tuple[dict[Coord, float], dict[Coord, Coord]]:
    """Corre Dijkstra desde `source` y devuelve (distancias, predecesores)."""
    if not grid.has_node(source):
        raise ValueError(f"El nodo origen {source} no es transitable en el grid")

    distances: dict[Coord, float] = {source: 0}
    predecessors: dict[Coord, Coord] = {}
    visited: set[Coord] = set()
    heap: list[tuple[float, Coord]] = [(0, source)]

    while heap:
        dist_u, u = heapq.heappop(heap)
        if u in visited:
            continue
        visited.add(u)

        for v in grid.neighbors(u):
            weight = 1  # grid uniforme; extensible a pesos variables después
            new_dist = dist_u + weight
            if v not in distances or new_dist < distances[v]:
                distances[v] = new_dist
                predecessors[v] = u
                heapq.heappush(heap, (new_dist, v))

    return distances, predecessors


def shortest_distance(grid: WarehouseGrid, source: Coord, target: Coord) -> float:
    if not grid.has_node(target):
        raise ValueError(f"El nodo destino {target} no es transitable en el grid")

    distances, _ = _dijkstra_from_source(grid, source)
    if target not in distances:
        raise ValueError(f"El nodo {target} es inalcanzable desde {source}")
    return distances[target]


def shortest_path(grid: WarehouseGrid, source: Coord, target: Coord) -> list[Coord]:
    if not grid.has_node(target):
        raise ValueError(f"El nodo destino {target} no es transitable en el grid")

    distances, predecessors = _dijkstra_from_source(grid, source)
    if target not in distances:
        raise ValueError(f"El nodo {target} es inalcanzable desde {source}")

    path = [target]
    current = target
    while current != source:
        current = predecessors[current]
        path.append(current)
    path.reverse()
    return path
