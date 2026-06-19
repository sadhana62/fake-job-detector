export default function ResultReport({ result }) {
  const { label, confidence, flags } = result
  const isFake = label === 'fake'
  const pct = Math.max(0, Math.min(100, Math.round(confidence)))

  const fillColor = isFake ? 'var(--red)' : 'var(--green)'

  return (
    <div className="report">
      <div className={`report-header ${isFake ? 'verdict-fake' : 'verdict-real'}`}>
        <div>
          <div className="verdict-label">
            {isFake ? 'Likely fake' : 'Likely legitimate'}
          </div>
          <div className="verdict-sub">
            Based on title, description, company and salary signals
          </div>
        </div>
      </div>

      <div className="gauge-wrap">
        <div className="gauge-track">
          <div
            className="gauge-fill"
            style={{ width: `${pct}%`, background: fillColor }}
          />
        </div>
        <div className="gauge-ticks">
          <span>0</span>
          <span>25</span>
          <span>50</span>
          <span>75</span>
          <span>100</span>
        </div>
        <div className="gauge-readout">
          <span className="pct">{pct}%</span>
          <span className="pct-label">confidence</span>
        </div>
      </div>

      <div className="flags">
        <p className="flags-title">Detected signals</p>
        {flags && flags.length > 0 ? (
          flags.map((flag, i) => (
            <div className="flag-item" key={i}>
              <span className={`flag-sev ${flag.severity || 'low'}`} />
              <span className="flag-text">{flag.text}</span>
            </div>
          ))
        ) : (
          <p className="no-flags">No notable red flags detected.</p>
        )}
      </div>
    </div>
  )
}
