import { useState } from 'react'
import WarehouseGrid from './components/WarehouseGrid'
import ProductPanel from './components/ProductPanel'
import MetricsPanel from './components/MetricsPanel'
import { createWarehouse, setCells, createProduct, computeRoute } from './api'

const MODES = [
  { key: 'shelf', label: 'Estante' },
  { key: 'walkable', label: 'Pasillo' },
  { key: 'entrance', label: 'Entrada' },
  { key: 'product', label: '+ Producto' },
]

export default function App() {
  const [warehouse, setWarehouse] = useState(null)
  const [setupForm, setSetupForm] = useState({ name: 'Almacén Demo', width: 12, height: 7 })
  const [creating, setCreating] = useState(false)
  const [error, setError] = useState(null)

  const [cellTypes, setCellTypes] = useState({})
  const [entrance, setEntrance] = useState(null)
  const [mode, setMode] = useState('shelf')
  const [products, setProducts] = useState([])
  const [pendingCell, setPendingCell] = useState(null)
  const [pendingName, setPendingName] = useState('')

  const [savingLayout, setSavingLayout] = useState(false)
  const [routeResult, setRouteResult] = useState(null)
  const [calculating, setCalculating] = useState(false)

  async function handleCreateWarehouse(e) {
    e.preventDefault()
    setCreating(true)
    setError(null)
    try {
      const wh = await createWarehouse({
        name: setupForm.name,
        gridWidth: Number(setupForm.width),
        gridHeight: Number(setupForm.height),
      })
      setWarehouse(wh)
    } catch (err) {
      setError(err.message)
    } finally {
      setCreating(false)
    }
  }

  function handleCellClick(x, y) {
    const key = `${x},${y}`

    if (mode === 'product') {
      if ((cellTypes[key] || 'walkable') !== 'walkable') return
      setPendingCell({ x, y })
      setPendingName('')
      return
    }

    if (mode === 'entrance') {
      setEntrance({ x, y })
      setCellTypes((prev) => ({ ...prev, [key]: 'entrance' }))
      return
    }

    setCellTypes((prev) => ({ ...prev, [key]: mode }))
  }

  async function handleConfirmProduct() {
    if (!pendingCell || !pendingName.trim()) return
    try {
      const sku = `SKU-${String(products.length + 1).padStart(3, '0')}`
      const product = await createProduct(warehouse.id, {
        sku,
        name: pendingName.trim(),
        x: pendingCell.x,
        y: pendingCell.y,
      })
      setProducts((prev) => [...prev, product])
      setPendingCell(null)
      setPendingName('')
    } catch (err) {
      setError(err.message)
    }
  }

  async function handleSaveLayout() {
    setSavingLayout(true)
    setError(null)
    try {
      const cells = Object.entries(cellTypes).map(([key, type]) => {
        const [x, y] = key.split(',').map(Number)
        return { x, y, type }
      })
      if (cells.length > 0) {
        await setCells(warehouse.id, cells)
      }
    } catch (err) {
      setError(err.message)
    } finally {
      setSavingLayout(false)
    }
  }

  async function handleCalculateRoute() {
    if (!entrance || products.length === 0) return
    setCalculating(true)
    setError(null)
    try {
      const result = await computeRoute(warehouse.id, {
        productIds: products.map((p) => p.id),
        startX: entrance.x,
        startY: entrance.y,
      })
      setRouteResult(result)
    } catch (err) {
      setError(err.message)
      setRouteResult(null)
    } finally {
      setCalculating(false)
    }
  }

  if (!warehouse) {
    return (
      <div style={{ maxWidth: 420, margin: '80px auto', padding: 24 }}>
        <div className="panel">
          <div className="panel-title">
            <span>Nuevo almacén</span>
          </div>
          <form onSubmit={handleCreateWarehouse} style={{ display: 'flex', flexDirection: 'column', gap: 12 }}>
            <Field label="Nombre">
              <input
                value={setupForm.name}
                onChange={(e) => setSetupForm({ ...setupForm, name: e.target.value })}
                style={inputStyle}
              />
            </Field>
            <div style={{ display: 'flex', gap: 10 }}>
              <Field label="Ancho">
                <input
                  type="number"
                  min={1}
                  value={setupForm.width}
                  onChange={(e) => setSetupForm({ ...setupForm, width: e.target.value })}
                  style={inputStyle}
                />
              </Field>
              <Field label="Alto">
                <input
                  type="number"
                  min={1}
                  value={setupForm.height}
                  onChange={(e) => setSetupForm({ ...setupForm, height: e.target.value })}
                  style={inputStyle}
                />
              </Field>
            </div>
            {error && <p style={{ color: 'var(--accent-hazard)', fontSize: 12 }}>{error}</p>}
            <button className="primary-btn" disabled={creating}>
              {creating ? 'Creando...' : 'Crear almacén'}
            </button>
          </form>
        </div>
      </div>
    )
  }

  return (
    <div style={{ maxWidth: 1180, margin: '0 auto', padding: 24 }}>
      <header
        style={{
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'space-between',
          borderBottom: '1px solid var(--grid-line)',
          paddingBottom: 18,
          marginBottom: 24,
        }}
      >
        <div style={{ display: 'flex', alignItems: 'center', gap: 12 }}>
          <div
            style={{
              width: 34,
              height: 34,
              background: 'var(--accent-hazard)',
              borderRadius: 4,
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              fontFamily: 'var(--font-display)',
              fontWeight: 700,
              color: 'var(--bg-void)',
            }}
          >
            W
          </div>
          <h1
            style={{
              fontFamily: 'var(--font-display)',
              fontWeight: 600,
              fontSize: 20,
              letterSpacing: '0.04em',
              textTransform: 'uppercase',
            }}
          >
            {warehouse.name}
          </h1>
        </div>
        <div
          style={{
            display: 'flex',
            alignItems: 'center',
            gap: 8,
            fontFamily: 'var(--font-mono)',
            fontSize: 12,
            color: 'var(--text-muted)',
          }}
        >
          <span
            style={{
              width: 7,
              height: 7,
              borderRadius: '50%',
              background: 'var(--accent-signal)',
              boxShadow: '0 0 0 3px rgba(61, 220, 151, 0.15)',
            }}
          />
          {warehouse.grid_width}×{warehouse.grid_height}
        </div>
      </header>

      {error && (
        <div style={{ background: 'rgba(255,107,53,0.1)', border: '1px solid var(--accent-hazard)', borderRadius: 4, padding: 10, marginBottom: 16, fontSize: 13 }}>
          {error}
        </div>
      )}

      <div style={{ display: 'grid', gridTemplateColumns: '1.4fr 1fr', gap: 24 }}>
        <div className="panel">
          <div className="panel-title">
            <span>Layout del almacén</span>
            <button
              onClick={handleSaveLayout}
              disabled={savingLayout}
              style={{
                background: 'transparent',
                border: '1px solid var(--grid-line)',
                color: 'var(--text-muted)',
                borderRadius: 4,
                padding: '4px 10px',
                fontSize: 11,
                textTransform: 'none',
                letterSpacing: 0,
              }}
            >
              {savingLayout ? 'Guardando...' : 'Guardar layout'}
            </button>
          </div>

          <div style={{ display: 'flex', gap: 6, marginBottom: 16 }}>
            {MODES.map((m) => (
              <button
                key={m.key}
                onClick={() => setMode(m.key)}
                style={{
                  flex: 1,
                  background: mode === m.key ? 'rgba(255, 107, 53, 0.12)' : 'transparent',
                  border: `1px solid ${mode === m.key ? 'var(--accent-hazard)' : 'var(--grid-line)'}`,
                  color: mode === m.key ? 'var(--accent-hazard)' : 'var(--text-muted)',
                  fontSize: 12,
                  fontWeight: 500,
                  padding: '8px 6px',
                  borderRadius: 4,
                }}
              >
                {m.label}
              </button>
            ))}
          </div>

          <WarehouseGrid
            width={warehouse.grid_width}
            height={warehouse.grid_height}
            cellTypes={cellTypes}
            products={products}
            routePath={routeResult?.full_path}
            onCellClick={handleCellClick}
          />

          <div style={{ display: 'flex', gap: 16, marginTop: 14, fontSize: 11, color: 'var(--text-muted)', flexWrap: 'wrap' }}>
            <LegendItem color="#141b22" bordered label="Pasillo" />
            <LegendItem
              color="repeating-linear-gradient(45deg, var(--accent-caution), var(--accent-caution) 3px, #2a2015 3px, #2a2015 6px)"
              label="Estante"
            />
            <LegendItem color="var(--accent-signal)" label="Entrada" />
            <LegendItem color="var(--accent-hazard)" round label="Producto" />
          </div>
        </div>

        <div style={{ display: 'flex', flexDirection: 'column', gap: 18 }}>
          <ProductPanel
            products={products}
            pendingCell={pendingCell}
            pendingName={pendingName}
            onPendingNameChange={setPendingName}
            onConfirmProduct={handleConfirmProduct}
            onCancelPending={() => setPendingCell(null)}
            hasEntrance={Boolean(entrance)}
            onCalculateRoute={handleCalculateRoute}
            loading={calculating}
          />
          <MetricsPanel result={routeResult} products={products} />
        </div>
      </div>
    </div>
  )
}

function Field({ label, children }) {
  return (
    <label style={{ display: 'flex', flexDirection: 'column', gap: 6, flex: 1 }}>
      <span style={{ fontSize: 11, color: 'var(--text-muted)', textTransform: 'uppercase', letterSpacing: '0.06em' }}>
        {label}
      </span>
      {children}
    </label>
  )
}

function LegendItem({ color, label, bordered, round }) {
  return (
    <div style={{ display: 'flex', alignItems: 'center', gap: 6 }}>
      <div
        style={{
          width: 12,
          height: 12,
          borderRadius: round ? '50%' : 2,
          background: color,
          border: bordered ? '1px solid var(--grid-line)' : 'none',
        }}
      />
      {label}
    </div>
  )
}

const inputStyle = {
  background: 'var(--bg-void)',
  border: '1px solid var(--grid-line)',
  borderRadius: 4,
  color: 'var(--text-primary)',
  padding: '8px 10px',
  fontSize: 13,
}
