"""
Tests de integración de la API REST.
Usa una base de datos SQLite en memoria, aislada por test.

Escritos ANTES de implementar database.py, models, schemas y routers (TDD).
"""
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.main import app
from app.database import Base, get_db

TEST_DB_URL = "sqlite:///:memory:"

engine = create_engine(
    TEST_DB_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture(autouse=True)
def setup_database():
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)


def _create_test_warehouse(width=5, height=5):
    response = client.post(
        "/warehouses", json={"name": "Almacen Test", "grid_width": width, "grid_height": height}
    )
    return response.json()["id"]


def _mark_all_walkable(warehouse_id, width, height):
    cells = [{"x": x, "y": y, "type": "walkable"} for x in range(width) for y in range(height)]
    response = client.post(f"/warehouses/{warehouse_id}/cells", json={"cells": cells})
    assert response.status_code == 200


def test_create_warehouse_returns_id_and_data():
    response = client.post(
        "/warehouses", json={"name": "Almacen Central", "grid_width": 5, "grid_height": 5}
    )
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "Almacen Central"
    assert data["grid_width"] == 5
    assert "id" in data


def test_create_warehouse_rejects_invalid_dimensions():
    response = client.post(
        "/warehouses", json={"name": "Bad", "grid_width": 0, "grid_height": 5}
    )
    assert response.status_code == 422


def test_set_cells_for_warehouse():
    wid = _create_test_warehouse()
    _mark_all_walkable(wid, 5, 5)


def test_set_cells_rejects_out_of_bounds():
    wid = _create_test_warehouse(width=3, height=3)
    response = client.post(
        f"/warehouses/{wid}/cells", json={"cells": [{"x": 10, "y": 10, "type": "walkable"}]}
    )
    assert response.status_code == 400


def test_create_product_requires_walkable_cell():
    wid = _create_test_warehouse()
    response = client.post(
        f"/warehouses/{wid}/products", json={"sku": "SKU1", "name": "Producto 1", "x": 2, "y": 2}
    )
    assert response.status_code == 400


def test_create_and_list_products():
    wid = _create_test_warehouse()
    _mark_all_walkable(wid, 5, 5)

    response = client.post(
        f"/warehouses/{wid}/products", json={"sku": "SKU1", "name": "Producto 1", "x": 2, "y": 2}
    )
    assert response.status_code == 201

    response = client.get(f"/warehouses/{wid}/products")
    assert response.status_code == 200
    products = response.json()
    assert len(products) == 1
    assert products[0]["sku"] == "SKU1"


def test_compute_route_returns_optimized_path():
    wid = _create_test_warehouse()
    _mark_all_walkable(wid, 5, 5)

    p1 = client.post(
        f"/warehouses/{wid}/products", json={"sku": "A", "name": "A", "x": 4, "y": 0}
    ).json()
    p2 = client.post(
        f"/warehouses/{wid}/products", json={"sku": "B", "name": "B", "x": 0, "y": 4}
    ).json()

    response = client.post(
        f"/warehouses/{wid}/route",
        json={"product_ids": [p1["id"], p2["id"]], "start_x": 0, "start_y": 0},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["optimized_distance"] > 0
    assert len(data["full_path"]) > 0


def test_compute_route_with_unknown_product_id_returns_404():
    wid = _create_test_warehouse()
    _mark_all_walkable(wid, 5, 5)

    response = client.post(
        f"/warehouses/{wid}/route",
        json={"product_ids": ["nonexistent-id"], "start_x": 0, "start_y": 0},
    )
    assert response.status_code == 404


def test_route_history_records_past_requests():
    wid = _create_test_warehouse()
    _mark_all_walkable(wid, 5, 5)
    p1 = client.post(
        f"/warehouses/{wid}/products", json={"sku": "A", "name": "A", "x": 4, "y": 0}
    ).json()

    client.post(
        f"/warehouses/{wid}/route",
        json={"product_ids": [p1["id"]], "start_x": 0, "start_y": 0},
    )

    response = client.get(f"/warehouses/{wid}/route-history")
    assert response.status_code == 200
    history = response.json()
    assert len(history) == 1
    assert history[0]["optimized_distance"] >= 0


def test_route_for_nonexistent_warehouse_returns_404():
    response = client.get("/warehouses/does-not-exist/products")
    assert response.status_code == 404
