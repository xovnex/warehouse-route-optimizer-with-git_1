export default function ProductPanel({
  products,
  pendingCell,
  pendingName,
  onPendingNameChange,
  onConfirmProduct,
  onCancelPending,
  hasEntrance,
  onCalculateRoute,
  loading,
}) {
  return (
    <div className="panel">
      <div className="panel-title">
        <span>Pedido a recolectar</span>
      </div>

      {pendingCell && (
        <div
          style={{
            background: 'var(--bg-void)',
            border: '1px solid var(--accent-hazard)',
            borderRadius: 4,
            padding: 10,
            marginBottom: 12,
            display: 'flex',
            gap: 8,
          }}
        >
          <input
            autoFocus
            placeholder="Nombre del producto"
            value={pendingName}
            onChange={(e) => onPendingNameChange(e.target.value)}
            onKeyDown={(e) => e.key === 'Enter' && onConfirmProduct()}
            style={{
              flex: 1,
              background: 'var(--surface-steel)',
              border: '1px solid var(--grid-line)',
              borderRadius: 4,
              color: 'var(--text-primary)',
              padding: '6px 8px',
              fontSize: 13,
            }}
          />
          <button
            onClick={onConfirmProduct}
            style={{
              background: 'var(--accent-hazard)',
              color: 'var(--bg-void)',
              border: 'none',
              borderRadius: 4,
              padding: '0 12px',
              fontWeight: 500,
              fontSize: 13,
            }}
          >
            Agregar
          </button>
          <button
            onClick={onCancelPending}
            style={{
              background: 'transparent',
              border: '1px solid var(--grid-line)',
              color: 'var(--text-muted)',
              borderRadius: 4,
              padding: '0 10px',
              fontSize: 13,
            }}
          >
            ×
          </button>
        </div>
      )}

      <div style={{ display: 'flex', flexDirection: 'column', gap: 6, marginBottom: 14, maxHeight: 220, overflowY: 'auto' }}>
        {products.length === 0 ? (
          <div style={{ fontSize: 12, color: 'var(--text-muted)', fontStyle: 'italic', padding: '8px 0' }}>
            Selecciona &quot;+ Producto&quot; y haz clic en un pasillo del mapa
          </div>
        ) : (
          products.map((p, i) => (
            <div
              key={p.id}
              style={{
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'space-between',
                background: 'var(--bg-void)',
                border: '1px solid var(--grid-line)',
                borderRadius: 4,
                padding: '8px 10px',
                fontSize: 13,
              }}
            >
              <span style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
                <span
                  style={{
                    width: 16,
                    height: 16,
                    borderRadius: '50%',
                    background: 'var(--accent-hazard)',
                    color: 'var(--bg-void)',
                    fontFamily: 'var(--font-mono)',
                    fontSize: 9,
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                  }}
                >
                  {i + 1}
                </span>
                {p.name}
              </span>
              <span style={{ fontFamily: 'var(--font-mono)', color: 'var(--text-muted)', fontSize: 11 }}>
                ({p.x},{p.y})
              </span>
            </div>
          ))
        )}
      </div>

      <button
        className="primary-btn"
        disabled={!hasEntrance || products.length === 0 || loading}
        onClick={onCalculateRoute}
      >
        {loading ? 'Calculando...' : 'Calcular ruta óptima'}
      </button>

      {!hasEntrance && (
        <p style={{ fontSize: 11, color: 'var(--text-muted)', marginTop: 8 }}>
          Marca un punto de entrada en el mapa antes de calcular la ruta.
        </p>
      )}
    </div>
  )
}
