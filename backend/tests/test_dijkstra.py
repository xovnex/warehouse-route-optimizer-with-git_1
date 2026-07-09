"""
Tests para el algoritmo de Dijkstra sobre WarehouseGrid.
Escritos ANTES de la implementación (TDD).
"""
import pytest
from app.algorithms.graph import WarehouseGrid
from app.algorithms.dijkstra import shortest_path, shortest_distance


def _straight_line_grid():
    """Grid 4x1 totalmente transitable: (0,0)-(1,0)-(2,0)-(3,0)"""
    grid = WarehouseGrid(width=4, height=1)
    for x in range(4):
        grid.set_cell(x, 0, "walkable")
    return grid


def test_distance_between_adjacent_cells_is_one():
    grid = _straight_line_grid()
    assert shortest_distance(grid, (0, 0), (1, 0)) == 1


def test_distance_along_straight_line():
    grid = _straight_line_grid()
    assert shortest_distance(grid, (0, 0), (3, 0)) == 3


def test_distance_to_self_is_zero():
    grid = _straight_line_grid()
    assert shortest_distance(grid, (0, 0), (0, 0)) == 0


def test_path_avoids_shelf_obstacle():
    """El camino debe rodear un estante, no atravesarlo."""
    grid = WarehouseGrid(width=3, height=2)
    grid.set_cell(0, 0, "walkable")
    grid.set_cell(1, 0, "shelf")
    grid.set_cell(2, 0, "walkable")
    grid.set_cell(0, 1, "walkable")
    grid.set_cell(1, 1, "walkable")
    grid.set_cell(2, 1, "walkable")

    # Ruta directa (1,0) bloqueada -> debe rodear por la fila de abajo
    distance = shortest_distance(grid, (0, 0), (2, 0))
    assert distance == 4  # (0,0)->(0,1)->(1,1)->(2,1)->(2,0)


def test_unreachable_node_raises_error():
    """Un nodo rodeado de estantes debe ser reportado como inalcanzable."""
    grid = WarehouseGrid(width=3, height=3)
    for x in range(3):
        for y in range(3):
            grid.set_cell(x, y, "walkable")
    grid.set_cell(1, 0, "shelf")
    grid.set_cell(0, 1, "shelf")
    grid.set_cell(1, 2, "shelf")
    grid.set_cell(2, 1, "shelf")
    # (1,1) sigue siendo walkable (es nodo), pero queda aislado sin vecinos
    assert grid.has_node((1, 1))
    assert grid.neighbors((1, 1)) == set()

    with pytest.raises(ValueError):
        shortest_distance(grid, (0, 0), (1, 1))


def test_shortest_path_returns_full_route():
    grid = _straight_line_grid()
    path = shortest_path(grid, (0, 0), (3, 0))
    assert path == [(0, 0), (1, 0), (2, 0), (3, 0)]
