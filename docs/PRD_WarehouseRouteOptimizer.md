# PRD: WarehouseRoute Optimizer
### Sistema de optimización de rutas de picking para almacenes/logística

**Autor:** Gian
**Fecha:** Julio 2026
**Versión:** 1.0 (Draft)

---

## 1. Resumen ejecutivo

WarehouseRoute Optimizer es un sistema que calcula la ruta más corta y eficiente para que un operario recolecte múltiples productos dentro de un almacén, reduciendo tiempo de picking y distancia recorrida. Se basa en algoritmos de grafos (Dijkstra / A*) aplicados a un layout real de estantes y pasillos.

**Por qué importa:** el picking (recolección de productos) representa hasta el 50-60% del tiempo operativo en un almacén. Optimizar rutas es uno de los problemas con mayor ROI directo en logística — y es un caso de uso que empresas peruanas (retail, agroexportación, e-commerce) y globales (3PL, warehouse tech) entienden y valoran inmediatamente en una entrevista.

---

## 2. Problema

Los almacenes pequeños/medianos en Perú (y muchos en el extranjero) todavía asignan rutas de picking de forma manual o con lógica muy básica (ej. "por número de pasillo"), lo que genera:

- Recorridos innecesariamente largos
- Tiempo perdido por operario
- Dificultad para escalar cuando aumenta el número de pedidos simultáneos

---

## 3. Objetivo del producto

Construir una herramienta que, dado un layout de almacén y una lista de productos a recolectar, calcule automáticamente la ruta óptima (o casi óptima) para minimizar distancia/tiempo recorrido.

**Objetivo de portafolio:** demostrar dominio de estructuras de datos, algoritmos de grafos, diseño de sistemas y capacidad de construir un producto completo (backend + frontend + documentación), no solo un script.

---

## 4. Usuarios objetivo

| Usuario | Necesidad |
|---|---|
| Operario de almacén | Recibir una ruta clara de recolección |
| Supervisor/Admin | Configurar el layout del almacén y ver métricas |
| Reclutador/Cliente freelance (audiencia real del portafolio) | Entender rápido el valor técnico y de negocio del proyecto |

---

## 5. Alcance de la v1 (MVP)

### Incluye:
- Editor visual simple de layout de almacén (grid de estantes/pasillos, tipo mapa 2D)
- Definición de "ubicaciones" de productos dentro del grid
- Input de lista de productos a recoger (pedido)
- Cálculo de ruta óptima entre múltiples puntos (variante de TSP + Dijkstra/A* para distancias)
- Visualización de la ruta sobre el mapa
- Métricas: distancia total, tiempo estimado, comparación vs. ruta "ingenua" (sin optimizar)

### NO incluye (futuras fases):
- Múltiples operarios simultáneos (asignación de tareas)
- Integración con inventario en tiempo real / base de datos externa
- Restricciones físicas complejas (peso máximo, pasillos de un solo sentido)
- App móvil nativa

---

## 6. Funcionalidades core

1. **Editor de almacén:** crear grid, marcar estantes/obstáculos, marcar pasillos transitables
2. **Gestión de productos:** asignar productos a coordenadas del grid
3. **Motor de optimización:** algoritmo de ruta más corta entre múltiples puntos (Dijkstra para distancias par-a-par + heurística tipo "nearest neighbor" o 2-opt para el orden de visita)
4. **Visualizador de ruta:** mostrar el camino sobre el mapa, paso a paso
5. **Dashboard de métricas:** distancia optimizada vs. no optimizada, tiempo estimado, % de mejora

---

## 7. Métricas de éxito (del proyecto como pieza de portafolio)

- El sistema reduce la distancia recorrida en al menos 20-30% frente a una ruta no optimizada (dato demostrable con casos de prueba)
- Código con tests, documentación clara y README profesional
- Demo funcional desplegada (no solo repo local)

---

## 8. Stack técnico propuesto

| Capa | Tecnología |
|---|---|
| Backend | Python (FastAPI) |
| Algoritmos | Dijkstra / A* + heurística TSP (implementación propia, no solo librería) |
| Frontend | React + Canvas/SVG para el mapa |
| Base de datos | PostgreSQL o SQLite (para MVP) |
| Testing | Pytest |
| Deploy | Backend en Railway/Render, frontend en Vercel |
| CI/CD | GitHub Actions (tests automáticos en cada push) |

---

## 9. Roadmap por fases

- **Fase 1 (Semana 1-2):** Motor de algoritmos (grafo, Dijkstra, heurística de orden de visita) + tests
- **Fase 2 (Semana 2-3):** API REST (endpoints para crear almacén, agregar productos, calcular ruta)
- **Fase 3 (Semana 3-4):** Frontend con editor visual y visualización de ruta
- **Fase 4 (Semana 4-5):** Métricas, pulido de diseño, deploy, documentación y README

---

## 10. Riesgos / cosas a validar

- El problema de "visitar N puntos en orden óptimo" es NP-hard (TSP) — para N grande, necesitamos heurísticas, no fuerza bruta. Hay que definir bien el límite de escala del MVP.
- El editor visual de almacén puede consumir más tiempo de desarrollo del esperado — hay que mantenerlo simple en v1.

---

## 11. Siguiente paso

Una vez validado este PRD, el siguiente paso natural es el diseño técnico (arquitectura del sistema, modelo de datos) y luego el diseño visual/UX antes de escribir código.
