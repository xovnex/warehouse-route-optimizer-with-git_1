"""
Tests para la heurística de orden de visita (variante de TSP: camino abierto,
no ciclo -- el operario no necesita volver al punto de partida).

Escritos ANTES de la implementación (TDD).
"""
import itertools
import math
import random
import pytest
from app.algorithms.tsp_heuristic import nearest_neighbor_order, two_opt, path_length, solve_tsp


def _euclidean_matrix(points: list[tuple[float, float]]) -> list[list[float]]:
    n = len(points)
    return [
        [math.dist(points[i], points[j]) for j in range(n)]
        for i in range(n)
    ]


def _brute_force_optimal_length(matrix: list[list[float]], start: int = 0) -> float:
    """Fuerza bruta: prueba todas las permutaciones (solo para N pequeño en tests)."""
    others = [i for i in range(len(matrix)) if i != start]
    best = math.inf
    for perm in itertools.permutations(others):
        order = [start] + list(perm)
        best = min(best, path_length(matrix, order))
    return best


def test_nearest_neighbor_visits_all_points_exactly_once():
    points = [(0, 0), (5, 5), (1, 1), (9, 0), (3, 3)]
    matrix = _euclidean_matrix(points)

    order = nearest_neighbor_order(matrix, start=0)

    assert sorted(order) == list(range(len(points)))
    assert order[0] == 0


def test_nearest_neighbor_picks_closest_point_greedily():
    """Caso simple donde el resultado esperado es obvio: línea recta."""
    # Puntos en línea: 0 -> 10 -> 20 -> 30, empezando en 0
    matrix = [
        [0, 10, 20, 30],
        [10, 0, 10, 20],
        [20, 10, 0, 10],
        [30, 20, 10, 0],
    ]
    order = nearest_neighbor_order(matrix, start=0)
    assert order == [0, 1, 2, 3]


def test_two_opt_never_worse_than_nearest_neighbor():
    """2-opt es un refinamiento: nunca debe empeorar el resultado de NN."""
    rng = random.Random(42)
    for _ in range(10):
        points = [(rng.uniform(0, 20), rng.uniform(0, 20)) for _ in range(7)]
        matrix = _euclidean_matrix(points)

        nn_order = nearest_neighbor_order(matrix, start=0)
        improved_order = two_opt(matrix, nn_order)

        assert path_length(matrix, improved_order) <= path_length(matrix, nn_order) + 1e-9


def test_solve_tsp_matches_brute_force_optimal_on_small_cases():
    """
    Para N pequeño, solve_tsp (NN + 2-opt con reinicios aleatorios) debe
    converger al óptimo real, validado por fuerza bruta.

    Nota: two_opt puro (una sola pasada desde NN) es búsqueda local y
    puede quedar en un óptimo local -- por eso solve_tsp usa reinicios.
    """
    rng = random.Random(7)
    for seed in range(15):
        points = [(rng.uniform(0, 10), rng.uniform(0, 10)) for _ in range(6)]
        matrix = _euclidean_matrix(points)

        result_order = solve_tsp(matrix, start=0, restarts=20, seed=seed)
        result_length = path_length(matrix, result_order)

        optimal_length = _brute_force_optimal_length(matrix, start=0)

        assert result_length == pytest.approx(optimal_length, abs=1e-6), (
            f"seed={seed}: solve_tsp dio {result_length}, óptimo real es {optimal_length}"
        )


def test_two_opt_keeps_start_point_fixed():
    points = [(0, 0), (5, 5), (1, 1), (9, 0)]
    matrix = _euclidean_matrix(points)
    nn_order = nearest_neighbor_order(matrix, start=0)
    result = two_opt(matrix, nn_order)
    assert result[0] == 0
