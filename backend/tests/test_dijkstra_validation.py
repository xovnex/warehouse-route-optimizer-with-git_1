"""
Valida que nuestro Dijkstra propio produce las mismas distancias
que networkx (implementación de referencia bien probada).

Esto documenta, con evidencia, que la implementación desde cero es correcta.
"""
import random
import networkx as nx
from app.algorithms.graph import WarehouseGrid
from app.algorithms.dijkstra import shortest_distance


def _random_grid(width: int, height: int, shelf_ratio: float, seed: int) -> WarehouseGrid:
    rng = random.Random(seed)
    grid = WarehouseGrid(width=width, height=height)
    for x in range(width):
        for y in range(height):
            cell_type = "shelf" if rng.random() < shelf_ratio else "walkable"
            grid.set_cell(x, y, cell_type)
    return grid


def _to_networkx(grid: WarehouseGrid) -> nx.Graph:
    g = nx.Graph()
    for node in grid.nodes():
        g.add_node(node)
        for neighbor in grid.neighbors(node):
            g.add_edge(node, neighbor, weight=1)
    return g


def test_matches_networkx_on_random_grids():
    """Compara distancias en 20 grids aleatorios distintos."""
    for seed in range(20):
        grid = _random_grid(width=8, height=8, shelf_ratio=0.2, seed=seed)
        nx_graph = _to_networkx(grid)

        nodes = grid.nodes()
        if len(nodes) < 2:
            continue

        rng = random.Random(seed + 1000)
        source, target = rng.sample(nodes, 2)

        if not nx.has_path(nx_graph, source, target):
            continue  # no comparable si networkx también lo considera inalcanzable

        expected = nx.shortest_path_length(nx_graph, source, target, weight="weight")
        actual = shortest_distance(grid, source, target)

        assert actual == expected, f"seed={seed}: esperado {expected}, obtuvo {actual}"
