"""
Schemas Pydantic para validación de entrada y serialización de salida.
"""
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field, ConfigDict


class WarehouseCreate(BaseModel):
    name: str
    grid_width: int = Field(gt=0)
    grid_height: int = Field(gt=0)


class WarehouseOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    name: str
    grid_width: int
    grid_height: int


class CellIn(BaseModel):
    x: int
    y: int
    type: Literal["walkable", "shelf", "entrance"]


class CellsBulkIn(BaseModel):
    cells: list[CellIn]


class ProductCreate(BaseModel):
    sku: str
    name: str
    x: int
    y: int


class ProductOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    sku: str
    name: str
    x: int
    y: int


class RouteRequestIn(BaseModel):
    product_ids: list[str] = Field(min_length=1)
    start_x: int
    start_y: int


class RouteResponse(BaseModel):
    full_path: list[tuple[int, int]]
    visit_order: list[tuple[int, int]]
    optimized_distance: float
    naive_distance: float
    improvement_pct: float


class RouteHistoryOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    product_ids: list[str]
    optimized_distance: float
    naive_distance: float
    improvement_pct: float
    created_at: datetime
