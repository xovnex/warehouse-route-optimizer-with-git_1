# WarehouseRoute Optimizer

Sistema de optimización de rutas de picking para almacenes. Dado el layout de un
almacén y una lista de productos a recolectar, calcula la ruta más corta usando
**Dijkstra** (implementado desde cero) + una **heurística de TSP** (Nearest
Neighbor + 2-opt con reinicios aleatorios) para el orden óptimo de visita.

El picking representa hasta el 50-60% del tiempo operativo en un almacén —
optimizar rutas es uno de los problemas con mayor ROI directo en logística.

## Demo#

- **Frontend (GitHub Pages):** https://xovnex.github.io/warehouse-route-optimizer/
- **API (backend):** desplegar según instrucciones abajo (Render/Railway)

> Nota: GitHub Pages solo sirve contenido estático, así que el frontend
> necesita que el backend esté desplegado por separado para que las
> llamadas a la API funcionen. Ver sección de despliegue.

## Arquitectura

\```
┌─────────────────┐ HTTP/JSON ┌──────────────────┐
│ Frontend │ ◄────────────────────► │ Backend (API) │
│ React + Vite │ │ FastAPI │
└─────────────────┘ └────────┬──────────┘
│
▼
┌──────────────────┐
│ Motor de rutas │
│ Dijkstra + TSP │
│ heurístico │
└────────┬──────────┘
│
▼
┌──────────────────┐
│ SQLite/Postgres │
└──────────────────┘
\```

Documentación completa de producto y arquitectura en [`docs/`](./docs).

## Por qué Dijkstra propio + heurística, no fuerza bruta

El orden óptimo de visita de N productos es un problema de tipo TSP
(Traveling Salesman) — NP-hard. Probar todas las permutaciones es factorial:
intratable computacionalmente para más de ~12 productos. Por eso el motor usa:

1. **Dijkstra** (con heap, O((V+E) log V)) para las distancias reales dentro
   del grid, respetando estantes/obstáculos — validado contra `networkx` en
   20 casos aleatorios (ver `backend/tests/test_dijkstra_validation.py`).
2. **Nearest Neighbor + 2-opt con reinicios aleatorios** para el orden de
   visita. 2-opt puro desde un solo punto de partida es búsqueda local y
   puede quedar atrapado en óptimos locales; los reinicios lo acercan
   consistentemente al óptimo global — validado contra fuerza bruta en
   casos pequeños (`backend/tests/test_tsp_heuristic.py`).

## Correr localmente

### Backend

\```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload
\```

API disponible en `http://localhost:8000` (docs interactivas en `/docs`).

### Frontend

\```bash
cd frontend
npm install
npm run dev
\```

App disponible en `http://localhost:5173`.

### Tests

\```bash
cd backend
pytest --cov=app --cov-report=term-missing -v
\```

31 tests, ~95% de cobertura en `app/algorithms`.

## Despliegue

### 1. Backend (Render)

Este repo incluye `render.yaml` para desplegar con un clic:

1. Entra a [render.com](https://render.com) → New → Blueprint
2. Conecta este repositorio
3. Render detecta `render.yaml` y crea el servicio automáticamente
4. Copia la URL pública que te da (algo como `https://warehouse-route-optimizer-api.onrender.com`)

### 2. Frontend (GitHub Pages)

**Importante:** en el repo, ve a **Settings → Pages** y cambia **Source** de
"Deploy from a branch" a **"GitHub Actions"**. Sin este cambio, GitHub usa su
build automático de Jekyll, que no sabe compilar una app de Vite/React y da 404.

Luego:

1. Ve a **Settings → Secrets and variables → Actions → Variables**
2. Crea una variable `VITE_API_URL` con la URL de tu backend en Render (paso anterior)
3. Push a `main`/`master` — el workflow `.github/workflows/deploy.yml` compila
   el frontend con el base path correcto y lo publica automáticamente
4. El sitio queda en `https://<tu-usuario>.github.io/warehouse-route-optimizer/`

### CI

`.github/workflows/ci.yml` corre los tests del backend y verifica el build
del frontend en cada push.

## Stack

Python · FastAPI · SQLAlchemy · React · Vite · GitHub Actions

## Licencia

MIT
