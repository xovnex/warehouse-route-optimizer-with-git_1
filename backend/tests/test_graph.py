"""
Tests para la construcción del grafo a partir de un grid de almacén.
Escritos ANTES de la implementación (TDD).
"""
from app.algorithms.graph import WarehouseGrid


def test_walkable_cells_become_nodes():
    """Una celda 'walkable' debe existir como nodo del grafo."""
    grid = WarehouseGrid(width=2, height=1)
    grid.set_cell(0, 0, "walkable")
    grid.set_cell(1, 0, "walkable")

    assert grid.has_node((0, 0))
    assert grid.has_node((1, 0))


def test_shelf_cells_are_not_nodes():
    """Una celda 'shelf' (estante) NO debe ser transitable."""
    grid = WarehouseGrid(width=2, height=1)
    grid.set_cell(0, 0, "walkable")
    grid.set_cell(1, 0, "shelf")

    assert grid.has_node((0, 0))
    assert not grid.has_node((1, 0))


def test_adjacent_walkable_cells_are_connected():
    """Dos celdas walkable adyacentes deben tener una arista entre ellas."""
    grid = WarehouseGrid(width=2, height=1)
    grid.set_cell(0, 0, "walkable")
    grid.set_cell(1, 0, "walkable")

    assert grid.are_connected((0, 0), (1, 0))


def test_non_adjacent_cells_are_not_directly_connected():
    """Celdas separadas por un estante no deben tener arista directa."""
    grid = WarehouseGrid(width=3, height=1)
    grid.set_cell(0, 0, "walkable")
    grid.set_cell(1, 0, "shelf")
    grid.set_cell(2, 0, "walkable")

    assert not grid.are_connected((0, 0), (2, 0))


def test_diagonal_cells_are_not_connected():
    """El movimiento es de 4 direcciones: diagonales no cuentan como adyacentes."""
    grid = WarehouseGrid(width=2, height=2)
    grid.set_cell(0, 0, "walkable")
    grid.set_cell(1, 1, "walkable")

    assert not grid.are_connected((0, 0), (1, 1))
