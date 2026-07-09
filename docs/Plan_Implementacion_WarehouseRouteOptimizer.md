# Plan de Implementación: WarehouseRoute Optimizer

**Autor:** Gian
**Fecha:** Julio 2026
**Versión:** 1.0
**Basado en:** PRD v1.0 + TRD v1.0

**Duración estimada total:** 4-5 semanas (ajustable según tu disponibilidad entre clases y freelance)

---

## Fase 0: Setup del proyecto (0.5 - 1 día)

- [ ] Crear repositorio en GitHub (`warehouse-route-optimizer`)
- [ ] Crear estructura de carpetas base (backend/frontend según TRD sección 5)
- [ ] Configurar entorno virtual Python + `requirements.txt` inicial (fastapi, uvicorn, sqlalchemy, pytest, networkx para tests de validación)
- [ ] Configurar proyecto React (Vite) en `/frontend`
- [ ] Crear `.gitignore`, `README.md` inicial (esqueleto, se completa al final)
- [ ] Primer commit: "Initial project structure"
- [ ] Copiar PRD y TRD a la carpeta `docs/` del repo

**Entregable:** repo vacío pero bien estructurado, ya en GitHub.

---

## Fase 1: Motor de algoritmos (Semana 1-2)

Esta es la fase más importante técnicamente — el corazón del proyecto.

- [ ] Implementar estructura de grafo a partir de un grid (`algorithms/graph.py`)
- [ ] Implementar Dijkstra propio (`algorithms/dijkstra.py`)
- [ ] Escribir tests unitarios de Dijkstra (`test_dijkstra.py`) — incluir caso de nodo inalcanzable
- [ ] Implementar heurística Nearest Neighbor para orden de visita (`algorithms/tsp_heuristic.py`)
- [ ] Implementar mejora 2-opt sobre el resultado de Nearest Neighbor
- [ ] Escribir tests de la heurística TSP, comparando resultados contra fuerza bruta en casos pequeños (≤6 puntos)
- [ ] Validar Dijkstra propio contra `networkx.shortest_path` en un caso de prueba (documentar la comparación)
- [ ] Función de reconstrucción de ruta completa (celda por celda)

**Entregable:** módulo `algorithms/` funcionando de forma aislada, con >80% de cobertura de tests, ejecutable desde un script simple sin necesidad de API todavía.

**Checkpoint:** en este punto ya puedes mostrar en una entrevista "aquí implementé Dijkstra y una heurística de TSP desde cero, con tests" — es el 60% del valor técnico del proyecto.

---

## Fase 2: Backend / API (Semana 2-3)

- [ ] Definir modelos SQLAlchemy (`warehouse`, `cell`, `product`, `route_request`)
- [ ] Configurar base de datos (SQLite para desarrollo local)
- [ ] Definir schemas Pydantic para requests/responses
- [ ] Implementar endpoint `POST /warehouses`
- [ ] Implementar endpoint `POST /warehouses/{id}/cells`
- [ ] Implementar endpoint `POST /warehouses/{id}/products`
- [ ] Implementar endpoint `GET /warehouses/{id}/products`
- [ ] Implementar endpoint `POST /warehouses/{id}/route` (conecta con el motor de algoritmos de Fase 1)
- [ ] Implementar endpoint `GET /warehouses/{id}/route-history`
- [ ] Tests de integración de la API (`test_api.py`)
- [ ] Configurar CORS para conexión con frontend
- [ ] Documentación automática de la API (Swagger, viene gratis con FastAPI) — revisar que se vea bien

**Entregable:** API funcional, probable con Postman/Swagger, que ya calcula rutas reales end-to-end.

---

## Fase 3: Frontend (Semana 3-4)

*(Esta fase es donde entran de lleno tus skills de diseño — la dejamos abierta a ajustes cuando los compartas)*

- [ ] Setup de conexión API (fetch/axios) desde React
- [ ] Componente `WarehouseGrid.jsx`: editor visual de grid (click para marcar estante/pasillo)
- [ ] Componente para seleccionar productos a recolectar (checklist o buscador)
- [ ] Componente `RoutePlayer.jsx`: visualización de la ruta calculada sobre el grid (animada paso a paso, idealmente)
- [ ] Componente `MetricsPanel.jsx`: mostrar distancia optimizada vs. naive, % de mejora
- [ ] Manejo de estados de carga/error (mientras se calcula la ruta)
- [ ] Responsive básico (que se vea bien en laptop al menos, no es prioridad mobile)

**Entregable:** frontend funcional conectado al backend, con demo visual clara del valor del proyecto.

---

## Fase 4: Pulido, CI/CD y despliegue (Semana 4-5)

- [ ] Configurar GitHub Actions (`ci.yml`): correr tests automáticamente en cada push
- [ ] Desplegar backend (Render o Railway)
- [ ] Desplegar frontend (Vercel)
- [ ] Conectar frontend desplegado con backend desplegado (variables de entorno)
- [ ] Grabar GIF o video corto de la demo funcionando
- [ ] Escribir README final: problema, solución, arquitectura (con el diagrama del TRD), cómo correrlo localmente, demo en vivo, decisiones técnicas clave (por qué Dijkstra + heurística TSP, no fuerza bruta)
- [ ] Revisar que el repo se vea "profesional": commits con mensajes claros, sin archivos basura, licencia (MIT), estructura limpia
- [ ] (Opcional pero recomendado) Escribir un post corto en LinkedIn explicando el proyecto y el problema que resuelve — genera visibilidad para freelance/trabajo

**Entregable final:** proyecto desplegado, público, documentado, listo para poner en tu CV/portafolio y mencionarlo en entrevistas.

---

## Cómo vamos a trabajar esto juntos

- Yo te ayudo fase por fase: revisamos código, resolvemos bugs, mejoramos el diseño cuando lleguemos a esa parte
- Al terminar cada fase, hacemos un mini-checkpoint para validar que todo esté sólido antes de avanzar
- Si en algún punto el tiempo aprieta (clases, freelance), ajustamos el alcance sin perder lo que más valor le da al portafolio (Fase 1 y Fase 4 son las que MÁS importan para una entrevista)

---

## Próximo paso inmediato

Cuando quieras, arrancamos con la **Fase 0 (setup del repo)** o, si prefieres, primero cerramos el tema de diseño visual (los skills que ibas a compartir) para tener el estilo definido antes de tocar el frontend en Fase 3.
