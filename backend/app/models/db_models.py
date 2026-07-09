"""
Modelos SQLAlchemy, siguiendo el modelo de datos definido en el TRD.

Nota de diseño: `Product` guarda (x, y) directamente en vez de una FK a
`Cell`, para simplificar el MVP -- evita tener que garantizar que exista
una fila `Cell` antes de poder registrar un producto. La validación de
que la celda sea 'walkable' se hace en el router antes de crear el
producto.
"""
import uuid

from sqlalchemy import Column, String, Integer, Float, ForeignKey, DateTime, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.database import Base


def gen_uuid() -> str:
    return str(uuid.uuid4())


class Warehouse(Base):
    __tablename__ = "warehouses"

    id = Column(String, primary_key=True, default=gen_uuid)
    name = Column(String, nullable=False)
    grid_width = Column(Integer, nullable=False)
    grid_height = Column(Integer, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    cells = relationship("Cell", back_populates="warehouse", cascade="all, delete-orphan")
    products = relationship("Product", back_populates="warehouse", cascade="all, delete-orphan")


class Cell(Base):
    __tablename__ = "cells"

    id = Column(String, primary_key=True, default=gen_uuid)
    warehouse_id = Column(String, ForeignKey("warehouses.id"), nullable=False)
    x = Column(Integer, nullable=False)
    y = Column(Integer, nullable=False)
    type = Column(String, nullable=False)  # walkable | shelf | entrance

    warehouse = relationship("Warehouse", back_populates="cells")


class Product(Base):
    __tablename__ = "products"

    id = Column(String, primary_key=True, default=gen_uuid)
    warehouse_id = Column(String, ForeignKey("warehouses.id"), nullable=False)
    sku = Column(String, nullable=False)
    name = Column(String, nullable=False)
    x = Column(Integer, nullable=False)
    y = Column(Integer, nullable=False)

    warehouse = relationship("Warehouse", back_populates="products")


class RouteRequest(Base):
    __tablename__ = "route_requests"

    id = Column(String, primary_key=True, default=gen_uuid)
    warehouse_id = Column(String, ForeignKey("warehouses.id"), nullable=False)
    product_ids = Column(JSON, nullable=False)
    optimized_distance = Column(Float, nullable=False)
    naive_distance = Column(Float, nullable=False)
    improvement_pct = Column(Float, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
