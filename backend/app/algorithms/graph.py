"""
Representación del layout del almacén como grafo no dirigido.

Cada celda 'walkable' es un nodo. Las aristas conectan celdas
adyacentes en 4 direcciones (arriba/abajo/izquierda/derecha),
con peso uniforme de 1 (una unidad de grid = una unidad de distancia).

Las celdas 'shelf' (estante) no son transitables y no generan nodos.
"""
from typing import Literal

CellType = Literal["walkable", "shelf", "entrance"]
Coord = tuple[int, int]


class WarehouseGrid:
    def __init__(self, width: int, height: int):
        if width <= 0 or height <= 0:
            raise ValueError("width y height deben ser positivos")
        self.width = width
        self.height = height
        self._cell_types: dict[Coord, CellType] = {}
        self._adjacency: dict[Coord, set[Coord]] = {}

    def set_cell(self, x: int, y: int, cell_type: CellType) -> None:
        if not (0 <= x < self.width and 0 <= y < self.height):
            raise ValueError(f"Coordenada ({x},{y}) fuera del grid {self.width}x{self.height}")

        coord = (x, y)
        self._cell_types[coord] = cell_type

        if cell_type == "walkable" or cell_type == "entrance":
            self._adjacency.setdefault(coord, set())
            self._connect_to_walkable_neighbors(coord)
        else:
            # Si antes era transitable y ahora es estante, se desconecta
            self._disconnect(coord)

    def _connect_to_walkable_neighbors(self, coord: Coord) -> None:
        x, y = coord
        candidates = [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)]
        for neighbor in candidates:
            if self.has_node(neighbor):
                self._adjacency[coord].add(neighbor)
                self._adjacency[neighbor].add(coord)

    def _disconnect(self, coord: Coord) -> None:
        if coord in self._adjacency:
            for neighbor in self._adjacency[coord]:
                self._adjacency[neighbor].discard(coord)
            del self._adjacency[coord]

    def has_node(self, coord: Coord) -> bool:
        return coord in self._adjacency

    def are_connected(self, a: Coord, b: Coord) -> bool:
        return self.has_node(a) and b in self._adjacency[a]

    def neighbors(self, coord: Coord) -> set[Coord]:
        return self._adjacency.get(coord, set())

    def nodes(self) -> list[Coord]:
        return list(self._adjacency.keys())
