const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

async function request(path, options = {}) {
  const response = await fetch(`${API_URL}${path}`, {
    headers: { 'Content-Type': 'application/json' },
    ...options,
  })

  if (!response.ok) {
    const body = await response.json().catch(() => ({}))
    throw new Error(body.detail || `Error ${response.status} al llamar ${path}`)
  }

  return response.json()
}

export function createWarehouse({ name, gridWidth, gridHeight }) {
  return request('/warehouses', {
    method: 'POST',
    body: JSON.stringify({ name, grid_width: gridWidth, grid_height: gridHeight }),
  })
}

export function setCells(warehouseId, cells) {
  return request(`/warehouses/${warehouseId}/cells`, {
    method: 'POST',
    body: JSON.stringify({ cells }),
  })
}

export function createProduct(warehouseId, { sku, name, x, y }) {
  return request(`/warehouses/${warehouseId}/products`, {
    method: 'POST',
    body: JSON.stringify({ sku, name, x, y }),
  })
}

export function listProducts(warehouseId) {
  return request(`/warehouses/${warehouseId}/products`)
}

export function computeRoute(warehouseId, { productIds, startX, startY }) {
  return request(`/warehouses/${warehouseId}/route`, {
    method: 'POST',
    body: JSON.stringify({ product_ids: productIds, start_x: startX, start_y: startY }),
  })
}

export function getRouteHistory(warehouseId) {
  return request(`/warehouses/${warehouseId}/route-history`)
}
