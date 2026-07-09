const CELL = 34
const GAP = 2

const CELL_CLASS_STYLES = {
  walkable: { background: '#141b22' },
  shelf: {
    background:
      'repeating-linear-gradient(45deg, var(--accent-caution), var(--accent-caution) 5px, #2a2015 5px, #2a2015 10px)',
    cursor: 'not-allowed',
  },
  entrance: { background: 'var(--accent-signal)' },
}

export default function WarehouseGrid({
  width,
  height,
  cellTypes,
  products,
  routePath,
  onCellClick,
}) {
  const pixelWidth = width * (CELL + GAP)
  const pixelHeight = height * (CELL + GAP)

  const cells = []
  for (let y = 0; y < height; y++) {
    for (let x = 0; x < width; x++) {
      const type = cellTypes[`${x},${y}`] || 'walkable'
      cells.push(
        <div
          key={`${x},${y}`}
          onClick={() => onCellClick(x, y)}
          style={{
            width: CELL,
            height: CELL,
            transition: 'filter 0.1s ease',
            ...CELL_CLASS_STYLES[type],
          }}
          onMouseEnter={(e) => (e.currentTarget.style.filter = 'brightness(1.25)')}
          onMouseLeave={(e) => (e.currentTarget.style.filter = 'none')}
        />
      )
    }
  }

  const toPixelCenter = (p) => [p.x * (CELL + GAP) + CELL / 2, p.y * (CELL + GAP) + CELL / 2]
  const pointsAttr = routePath ? routePath.map((p) => toPixelCenter({ x: p[0], y: p[1] }).join(',')).join(' ') : ''

  return (
    <div style={{ position: 'relative', display: 'inline-block' }}>
      <div
        style={{
          display: 'grid',
          gridTemplateColumns: `repeat(${width}, ${CELL}px)`,
          gridTemplateRows: `repeat(${height}, ${CELL}px)`,
          gap: GAP,
          background: 'var(--grid-line)',
          border: '1px solid var(--grid-line)',
        }}
      >
        {cells}
      </div>

      {products.map((p, i) => (
        <div
          key={p.id}
          style={{
            position: 'absolute',
            width: 22,
            height: 22,
            borderRadius: '50%',
            background: 'var(--accent-hazard)',
            color: 'var(--bg-void)',
            fontFamily: 'var(--font-mono)',
            fontWeight: 500,
            fontSize: 11,
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            top: p.y * (CELL + GAP) + 6,
            left: p.x * (CELL + GAP) + 6,
            pointerEvents: 'none',
            zIndex: 2,
          }}
        >
          {i + 1}
        </div>
      ))}

      {routePath && (
        <svg
          width={pixelWidth}
          height={pixelHeight}
          style={{ position: 'absolute', top: 0, left: 0, pointerEvents: 'none', zIndex: 1 }}
        >
          <polyline
            points={pointsAttr}
            style={{
              fill: 'none',
              stroke: 'var(--accent-hazard)',
              strokeWidth: 3,
              strokeLinecap: 'round',
              strokeLinejoin: 'round',
              strokeDasharray: '6 6',
              opacity: 0.85,
            }}
          >
            <animate attributeName="stroke-dashoffset" from="0" to="-24" dur="1s" repeatCount="indefinite" />
          </polyline>
        </svg>
      )}
    </div>
  )
}
