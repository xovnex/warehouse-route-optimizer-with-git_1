"""
Endpoints REST para almacenes, celdas, productos y cálculo de rutas.
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.db_models import Warehouse, Cell, Product, RouteRequest
from app.schemas.schemas import (
    WarehouseCreate,
    WarehouseOut,
    CellsBulkIn,
    ProductCreate,
    ProductOut,
    RouteRequestIn,
    RouteResponse,
    RouteHistoryOut,
)
from app.algorithms.graph import WarehouseGrid
from app.algorithms.route import compute_route

router = APIRouter(prefix="/warehouses", tags=["warehouses"])


def _get_warehouse_or_404(warehouse_id: str, db: Session) -> Warehouse:
    warehouse = db.get(Warehouse, warehouse_id)
    if warehouse is None:
        raise HTTPException(status_code=404, detail="Almacén no encontrado")
    return warehouse


@router.post("", response_model=WarehouseOut, status_code=201)
def create_warehouse(payload: WarehouseCreate, db: Session = Depends(get_db)):
    warehouse = Warehouse(
        name=payload.name,
        grid_width=payload.grid_width,
        grid_height=payload.grid_height,
    )
    db.add(warehouse)
    db.commit()
    db.refresh(warehouse)
    return warehouse


@router.post("/{warehouse_id}/cells")
def set_cells(warehouse_id: str, payload: CellsBulkIn, db: Session = Depends(get_db)):
    warehouse = _get_warehouse_or_404(warehouse_id, db)

    for cell_in in payload.cells:
        if not (0 <= cell_in.x < warehouse.grid_width and 0 <= cell_in.y < warehouse.grid_height):
            raise HTTPException(
                status_code=400,
                detail=(
                    f"Celda ({cell_in.x},{cell_in.y}) fuera del grid "
                    f"{warehouse.grid_width}x{warehouse.grid_height}"
                ),
            )
        existing = (
            db.query(Cell)
            .filter_by(warehouse_id=warehouse_id, x=cell_in.x, y=cell_in.y)
            .first()
        )
        if existing:
            existing.type = cell_in.type
        else:
            db.add(Cell(warehouse_id=warehouse_id, x=cell_in.x, y=cell_in.y, type=cell_in.type))

    db.commit()
    return {"updated": len(payload.cells)}


@router.post("/{warehouse_id}/products", response_model=ProductOut, status_code=201)
def create_product(warehouse_id: str, payload: ProductCreate, db: Session = Depends(get_db)):
    _get_warehouse_or_404(warehouse_id, db)

    cell = (
        db.query(Cell)
        .filter_by(warehouse_id=warehouse_id, x=payload.x, y=payload.y)
        .first()
    )
    if cell is None or cell.type != "walkable":
        raise HTTPException(
            status_code=400,
            detail=f"La celda ({payload.x},{payload.y}) no es transitable; no se puede ubicar un producto ahí",
        )

    product = Product(
        warehouse_id=warehouse_id, sku=payload.sku, name=payload.name, x=payload.x, y=payload.y
    )
    db.add(product)
    db.commit()
    db.refresh(product)
    return product


@router.get("/{warehouse_id}/products", response_model=list[ProductOut])
def list_products(warehouse_id: str, db: Session = Depends(get_db)):
    _get_warehouse_or_404(warehouse_id, db)
    return db.query(Product).filter_by(warehouse_id=warehouse_id).all()


def _build_grid(warehouse: Warehouse, db: Session) -> WarehouseGrid:
    grid = WarehouseGrid(width=warehouse.grid_width, height=warehouse.grid_height)
    for cell in db.query(Cell).filter_by(warehouse_id=warehouse.id).all():
        grid.set_cell(cell.x, cell.y, cell.type)
    return grid


@router.post("/{warehouse_id}/route", response_model=RouteResponse)
def calculate_route(warehouse_id: str, payload: RouteRequestIn, db: Session = Depends(get_db)):
    warehouse = _get_warehouse_or_404(warehouse_id, db)

    products = (
        db.query(Product)
        .filter(Product.warehouse_id == warehouse_id, Product.id.in_(payload.product_ids))
        .all()
    )
    if len(products) != len(payload.product_ids):
        raise HTTPException(
            status_code=404, detail="Uno o más product_ids no existen en este almacén"
        )

    grid = _build_grid(warehouse, db)
    start = (payload.start_x, payload.start_y)
    targets = [(p.x, p.y) for p in products]

    try:
        result = compute_route(grid, start, targets)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))

    db.add(
        RouteRequest(
            warehouse_id=warehouse_id,
            product_ids=payload.product_ids,
            optimized_distance=result.optimized_distance,
            naive_distance=result.naive_distance,
            improvement_pct=result.improvement_pct,
        )
    )
    db.commit()

    return RouteResponse(
        full_path=result.full_path,
        visit_order=result.visit_order,
        optimized_distance=result.optimized_distance,
        naive_distance=result.naive_distance,
        improvement_pct=result.improvement_pct,
    )


@router.get("/{warehouse_id}/route-history", response_model=list[RouteHistoryOut])
def route_history(warehouse_id: str, db: Session = Depends(get_db)):
    _get_warehouse_or_404(warehouse_id, db)
    return (
        db.query(RouteRequest)
        .filter_by(warehouse_id=warehouse_id)
        .order_by(RouteRequest.created_at.desc())
        .all()
    )
