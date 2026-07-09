# TRD: WarehouseRoute Optimizer
### Documento de Requerimientos Técnicos

**Autor:** Gian
**Fecha:** Julio 2026
**Versión:** 1.0 (Draft)
**Basado en:** PRD_WarehouseRouteOptimizer.md v1.0

---

## 1. Arquitectura general

```
┌─────────────────┐        HTTP/JSON        ┌──────────────────┐
│  Frontend        │  ◄────────────────────► │  Backend (API)    │
│  React + Canvas  │                          │  FastAPI          │
└─────────────────┘                          └────────┬──────────┘
                                                        │
                                                        ▼
                                              ┌──────────────────┐
                                              │  Motor de rutas   │
                                              │  (módulo Python)  │
                                              │  Dijkstra + TSP   │
                                              │  heurístico        │
                                              └────────┬──────────┘
                                                        │
                                                        ▼
                                              ┌──────────────────┐
                                              │  PostgreSQL/SQLite│
                                              └──────────────────┘
```

**Patrón:** arquitectura en capas simple (API → lógica de negocio/algoritmos → persistencia). Nada de microservicios para el MVP — sobre-ingeniería innecesaria en esta etapa.

---

## 2. Modelo de datos

### Tabla `warehouse`
| Campo | Tipo | Descripción |
|---|---|---|
| id | UUID (PK) | Identificador del almacén |
| name | string | Nombre del almacén |
| grid_width | int | Ancho del grid |
| grid_height | int | Alto del grid |
| created_at | timestamp | Fecha de creación |

### Tabla `cell`
| Campo | Tipo | Descripción |
|---|---|---|
| id | UUID (PK) | Identificador de celda |
| warehouse_id | UUID (FK) | Almacén al que pertenece |
| x | int | Coordenada X |
| y | int | Coordenada Y |
| type | enum | `walkable`, `shelf`, `entrance` |

### Tabla `product`
| Campo | Tipo | Descripción |
|---|---|---|
| id | UUID (PK) | Identificador de producto |
| warehouse_id | UUID (FK) | Almacén al que pertenece |
| sku | string | Código de producto |
| name | string | Nombre del producto |
| cell_id | UUID (FK) | Celda donde está ubicado |

### Tabla `route_request` (para guardar historial/métricas)
| Campo | Tipo | Descripción |
|---|---|---|
| id | UUID (PK) | Identificador de la solicitud |
| warehouse_id | UUID (FK) | Almacén |
| product_ids | array[UUID] | Productos solicitados |
| optimized_distance | float | Distancia de la ruta optimizada |
| naive_distance | float | Distancia de referencia sin optimizar |
| improvement_pct | float | % de mejora |
| created_at | timestamp | Fecha de la solicitud |

---

## 3. Diseño del algoritmo (núcleo técnico del proyecto)

Este es el corazón del portafolio, así que se implementa desde cero (no solo `networkx.shortest_path`), aunque se puede usar `networkx` internamente para validar resultados en tests.

### 3.1. Representación del grafo
- El grid del almacén se modela como grafo no dirigido
- Cada celda `walkable` es un nodo
- Aristas entre celdas adyacentes (4-direcciones: arriba/abajo/izq/der), peso = 1 (distancia uniforme en MVP; se puede extender a pesos variables después)
- Las celdas `shelf` (estantes) no son transitables → no generan aristas

### 3.2. Paso 1: distancias par-a-par
- Dijkstra desde cada nodo "de interés" (ubicación de productos + punto de entrada) hacia todos los demás nodos de interés
- Se construye una matriz de distancias N×N (N = número de productos + 1 punto de partida)

### 3.3. Paso 2: orden óptimo de visita (TSP)
- Problema: dado el punto de partida y N productos, encontrar el orden que minimiza la distancia total (variante de TSP - Traveling Salesman)
- **MVP:** heurística **Nearest Neighbor** (simple, O(N²), suficiente para N pequeño/mediano)
- **Mejora (si hay tiempo):** aplicar **2-opt** sobre el resultado de Nearest Neighbor para refinar la ruta (reduce el gap frente a la solución óptima)
- Justificación técnica a documentar en el README: TSP exacto es NP-hard (factorial), por lo que para N > ~12-15 productos se vuelve intratable computacionalmente — de ahí el uso de heurísticas

### 3.4. Paso 3: reconstrucción de ruta completa
- Una vez definido el orden de visita, se reconstruye el camino real celda-por-celda usando los caminos calculados en Dijkstra (no solo el orden de puntos, sino el path completo transitable)

### 3.5. Complejidad esperada
- Dijkstra por nodo de interés: O(V log V + E) — V = celdas del grid, E = aristas
- Nearest Neighbor: O(N²) sobre la matriz de distancias
- Total dominado por Dijkstra si el grid es grande, o por TSP si hay muchos productos

---

## 4. API — Endpoints (FastAPI)

| Método | Endpoint | Descripción |
|---|---|---|
| POST | `/warehouses` | Crear almacén (define grid) |
| POST | `/warehouses/{id}/cells` | Configurar celdas (estantes, pasillos, entrada) |
| POST | `/warehouses/{id}/products` | Registrar producto en una celda |
| GET | `/warehouses/{id}/products` | Listar productos del almacén |
| POST | `/warehouses/{id}/route` | Calcular ruta óptima dado un `product_ids[]` |
| GET | `/warehouses/{id}/route-history` | Ver historial de rutas calculadas (métricas) |

**Ejemplo de request/response para el endpoint clave:**

```json
POST /warehouses/{id}/route
{
  "product_ids": ["p1", "p5", "p12"]
}

Response:
{
  "ordered_path": [[0,0], [0,1], [1,1], ...],
  "visit_order": ["p1", "p12", "p5"],
  "optimized_distance": 24,
  "naive_distance": 38,
  "improvement_pct": 36.8
}
```

---

## 5. Estructura del repositorio

```
warehouse-route-optimizer/
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── models/          # SQLAlchemy models
│   │   ├── routers/         # Endpoints FastAPI
│   │   ├── algorithms/
│   │   │   ├── graph.py     # Construcción del grafo
│   │   │   ├── dijkstra.py
│   │   │   └── tsp_heuristic.py
│   │   └── schemas/         # Pydantic schemas
│   ├── tests/
│   │   ├── test_dijkstra.py
│   │   ├── test_tsp_heuristic.py
│   │   └── test_api.py
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── WarehouseGrid.jsx
│   │   │   ├── RoutePlayer.jsx
│   │   │   └── MetricsPanel.jsx
│   │   └── App.jsx
│   └── package.json
├── .github/workflows/ci.yml
├── README.md
└── docs/
    ├── PRD_WarehouseRouteOptimizer.md
    └── TRD_WarehouseRouteOptimizer.md
```

---

## 6. Requerimientos no funcionales

| Requerimiento | Detalle |
|---|---|
| Rendimiento | Cálculo de ruta debe responder en <2s para grids de hasta 50x50 y hasta 15 productos |
| Testing | Cobertura mínima 80% en el módulo `algorithms/` |
| CI/CD | Tests corren automáticamente en cada push (GitHub Actions) |
| Documentación | README con diagrama de arquitectura, instrucciones de instalación y demo en GIF |
| Despliegue | Backend accesible públicamente (Render/Railway), frontend en Vercel |

---

## 7. Casos de prueba clave (para validar el algoritmo)

1. Grid vacío con un solo producto → ruta = camino directo
2. Producto inalcanzable (rodeado de estantes) → error controlado, no crash
3. Grid con 10+ productos → validar que Nearest Neighbor + 2-opt mejora sobre ruta naive
4. Comparación contra `networkx` en un caso pequeño (validación de correctitud de Dijkstra propio)

---

## 8. Siguiente paso

Con el TRD definido, el siguiente paso sería el **diseño de UX/UI** (donde entran tus skills de diseño), y en paralelo se puede ir armando el esqueleto del repo (estructura de carpetas + CI básico) para tener una base limpia desde el día uno.
