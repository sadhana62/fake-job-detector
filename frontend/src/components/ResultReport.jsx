export default function ResultReport({ result }) {
  const { info, score } = result
  const pct = Math.max(0, Math.min(100, Math.round((score.total / 15) * 100)))
  const verdictTone =
    score.total <= 3 ? 'low' : score.total <= 7 ? 'medium' : 'high'

  const detailRows = [
    ['Company', info.company_name],
    ['Website', info.company_website],
    ['LinkedIn', info.linkedin_url],
    ['Job title', info.job_title],
    ['Location', info.location],
    ['Salary', info.salary],
    ['Experience', info.experience],
    ['Contact email', info.contact_email],
  ]

  function getSeverity(reason) {
    if (reason.startsWith('+3') || reason.startsWith('+2')) {
      return 'high'
    }

    if (reason.startsWith('+1')) {
      return 'medium'
    }

    return 'low'
  }

  return (
    <div className="report">
      <div className={`report-header verdict-${verdictTone}`}>
        <div>
          <div className="verdict-label">{score.verdict}</div>
          <div className="verdict-sub">Rule-based backend analysis summary</div>
        </div>
        <div className="score-badge">Score {score.total}</div>
      </div>

      <div className="gauge-wrap">
        <div className="gauge-track">
          <div className="gauge-fill" style={{ width: `${pct}%` }} />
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
          <span className="pct-label">risk intensity</span>
        </div>
      </div>

      <div className="report-grid">
        <section className="panel">
          <p className="flags-title">Why it was scored this way</p>
          {score.reasons && score.reasons.length > 0 ? (
            score.reasons.map((reason, i) => (
              <div className="flag-item" key={i}>
                <span className={`flag-sev ${getSeverity(reason)}`} />
                <span className="flag-text">{reason}</span>
              </div>
            ))
          ) : (
            <p className="no-flags">No suspicion reasons were returned.</p>
          )}
        </section>

        <section className="panel">
          <p className="flags-title">Extracted details</p>
          <div className="detail-list">
            {detailRows.map(([label, value]) => (
              <div className="detail-row" key={label}>
                <span className="detail-label">{label}</span>
                <span className="detail-value">{value || 'Not detected'}</span>
              </div>
            ))}
          </div>
        </section>
      </div>

      <div className="flags">
        <p className="flags-title">Matched scam phrases</p>
        {info.red_flags && info.red_flags.length > 0 ? (
          info.red_flags.map((flag, i) => (
            <div className="flag-item" key={i}>
              <span className="flag-sev high" />
              <span className="flag-text">{flag}</span>
            </div>
          ))
        ) : (
          <p className="no-flags">No explicit scam phrases were matched.</p>
        )}

        <p className="flags-title skills-title">Recognized skills</p>
        {info.skills && info.skills.length > 0 ? (
          <div className="skills-wrap">
            {info.skills.map((skill) => (
              <span className="skill-chip" key={skill}>
                {skill}
              </span>
            ))}
          </div>
        ) : (
          <p className="no-flags">No known skills were extracted.</p>
        )}
      </div>
    </div>
  )
}
