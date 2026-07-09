"""
Tests para la reconstrucción de ruta completa: dado un almacén y una lista
de productos a recolectar, calcula el orden óptimo de visita Y el camino
completo celda-por-celda (no solo el orden de puntos).

Escritos ANTES de la implementación (TDD).
"""
from app.algorithms.graph import WarehouseGrid
from app.algorithms.route import compute_route


def _open_grid(width: int, height: int) -> WarehouseGrid:
    grid = WarehouseGrid(width=width, height=height)
    for x in range(width):
        for y in range(height):
            grid.set_cell(x, y, "walkable")
    return grid


def test_route_visits_all_requested_points():
    grid = _open_grid(5, 5)
    start = (0, 0)
    targets = [(4, 0), (0, 4), (2, 2)]

    result = compute_route(grid, start, targets)

    assert set(targets).issubset(set(result.full_path))
    assert result.full_path[0] == start


def test_route_reports_optimized_and_naive_distance():
    grid = _open_grid(5, 5)
    start = (0, 0)
    targets = [(4, 0), (0, 4), (2, 2)]

    result = compute_route(grid, start, targets)

    assert result.optimized_distance > 0
    assert result.naive_distance >= result.optimized_distance
    assert 0 <= result.improvement_pct <= 100


def test_route_with_single_target_is_direct_path():
    grid = _open_grid(3, 1)
    start = (0, 0)
    targets = [(2, 0)]

    result = compute_route(grid, start, targets)

    assert result.full_path == [(0, 0), (1, 0), (2, 0)]
    assert result.optimized_distance == 2
    # con un solo destino, la ruta "naive" es la misma que la optimizada
    assert result.naive_distance == 2


def test_route_raises_for_unreachable_target():
    grid = WarehouseGrid(width=3, height=1)
    grid.set_cell(0, 0, "walkable")
    grid.set_cell(1, 0, "shelf")
    grid.set_cell(2, 0, "walkable")

    import pytest
    with pytest.raises(ValueError):
        compute_route(grid, (0, 0), [(2, 0)])
