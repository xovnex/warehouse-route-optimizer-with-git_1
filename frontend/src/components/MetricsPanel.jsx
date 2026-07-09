export default function MetricsPanel({ result, products }) {
  if (!result) return null

  const skuFor = (coord) => {
    const match = products.find((p) => p.x === coord[0] && p.y === coord[1])
    return match ? match.name : `(${coord[0]},${coord[1]})`
  }

  return (
    <div className="panel">
      <div className="panel-title">
        <span>Métricas de la ruta</span>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 10 }}>
        <MetricCard label="Dist. optimizada" value={result.optimized_distance} />
        <MetricCard label="Dist. sin optimizar" value={result.naive_distance} />
      </div>

      <div
        style={{
          background: 'var(--bg-void)',
          border: '1px solid var(--grid-line)',
          borderRadius: 4,
          padding: 12,
          marginTop: 10,
        }}
      >
        <div style={{ fontSize: 10, textTransform: 'uppercase', letterSpacing: '0.06em', color: 'var(--text-muted)', marginBottom: 6 }}>
          Mejora
        </div>
        <div style={{ fontFamily: 'var(--font-mono)', fontSize: 20, fontWeight: 500, color: 'var(--accent-signal)' }}>
          {result.improvement_pct.toFixed(0)}%
        </div>
      </div>

      <div className="panel-title" style={{ marginTop: 16 }}>
        <span>Orden de recolección</span>
      </div>
      <div style={{ display: 'flex', flexDirection: 'column', gap: 4 }}>
        {result.visit_order.map((coord, step) => (
          <div
            key={step}
            style={{
              display: 'flex',
              alignItems: 'center',
              gap: 10,
              fontSize: 12,
              fontFamily: 'var(--font-mono)',
              color: 'var(--text-muted)',
            }}
          >
            <span
              style={{
                width: 18,
                height: 18,
                borderRadius: '50%',
                background: 'var(--grid-line)',
                color: 'var(--text-primary)',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                fontSize: 10,
                flexShrink: 0,
              }}
            >
              {step}
            </span>
            <span>
              {step === 0 ? 'Entrada' : skuFor(coord)} — ({coord[0]},{coord[1]})
            </span>
          </div>
        ))}
      </div>
    </div>
  )
}

function MetricCard({ label, value }) {
  return (
    <div style={{ background: 'var(--bg-void)', border: '1px solid var(--grid-line)', borderRadius: 4, padding: 12 }}>
      <div style={{ fontSize: 10, textTransform: 'uppercase', letterSpacing: '0.06em', color: 'var(--text-muted)', marginBottom: 6 }}>
        {label}
      </div>
      <div style={{ fontFamily: 'var(--font-mono)', fontSize: 20, fontWeight: 500 }}>{value}</div>
    </div>
  )
}
