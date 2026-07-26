function renderLink(value) {
  if (!value) {
    return 'Not found'
  }

  return (
    <a href={value} target="_blank" rel="noreferrer" className="detail-link">
      {value}
    </a>
  )
}

export default function CompanyResearchReport({ result }) {
  const detailRows = [
    ['Detected company', result.company_name],
    ['Requested URL', result.requested_url],
    ['Final URL', result.final_url],
    ['Careers page', renderLink(result.careers_url)],
    ['LinkedIn', renderLink(result.linkedin_url)],
  ]

  return (
    <section className="company-report">
      <div className="company-report-header">
        <div>
          <p className="flags-title">Company website research</p>
          <h2>Website snapshot</h2>
        </div>
      </div>

      <div className="report-grid">
        <section className="panel">
          <p className="flags-title">Summary</p>
          <div className="detail-list">
            <div className="detail-row">
              <span className="detail-label">Page title</span>
              <span className="detail-value">
                {result.page_title || 'Not found'}
              </span>
            </div>
            <div className="detail-row">
              <span className="detail-label">Meta description</span>
              <span className="detail-value">
                {result.meta_description || 'Not found'}
              </span>
            </div>
            <div className="detail-row">
              <span className="detail-label">About summary</span>
              <span className="detail-value">
                {result.about_summary || 'Not enough visible text found'}
              </span>
            </div>
          </div>
        </section>

        <section className="panel">
          <p className="flags-title">Detected details</p>
          <div className="detail-list">
            {detailRows.map(([label, value]) => (
              <div className="detail-row" key={label}>
                <span className="detail-label">{label}</span>
                <span className="detail-value">{value || 'Not found'}</span>
              </div>
            ))}
          </div>
        </section>
      </div>

      <div className="flags">
        <p className="flags-title">Contact emails</p>
        {result.contact_emails?.length ? (
          result.contact_emails.map((email) => (
            <div className="flag-item" key={email}>
              <span className="flag-sev low" />
              <span className="flag-text">{email}</span>
            </div>
          ))
        ) : (
          <p className="no-flags">No public email was detected on the page.</p>
        )}

        <p className="flags-title skills-title">Contact phones</p>
        {result.contact_phones?.length ? (
          result.contact_phones.map((phone) => (
            <div className="flag-item" key={phone}>
              <span className="flag-sev low" />
              <span className="flag-text">{phone}</span>
            </div>
          ))
        ) : (
          <p className="no-flags">No public phone number was detected.</p>
        )}

        <p className="flags-title skills-title">Social links</p>
        {result.social_links?.length ? (
          result.social_links.map((link) => (
            <div className="flag-item" key={link}>
              <span className="flag-sev medium" />
              <a href={link} target="_blank" rel="noreferrer" className="flag-text detail-link">
                {link}
              </a>
            </div>
          ))
        ) : (
          <p className="no-flags">No major social links were detected.</p>
        )}
      </div>
    </section>
  )
}
