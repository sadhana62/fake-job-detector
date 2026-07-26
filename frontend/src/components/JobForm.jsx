import { useState } from 'react'
import { companyResearch } from '../api/companyResearch'
import { detectFakeJob } from '../api/detectFakeJob'
import CompanyResearchReport from './CompanyResearchReport'
import ResultReport from './ResultReport'

const sampleDescription = `Job Title: Remote Data Entry Associate
Company: Bright Peak Services
Compensation: $5000 per day

CONGRATULATIONS!!! You have been selected for an urgent work from home role.
No experience needed and no interview required.

Just pay a small registration fee to start immediately.
Send your bank details to hiring.manager2024@gmail.com
WhatsApp us to apply today!`

export default function JobForm() {
  const [description, setDescription] = useState('')
  const [companyUrl, setCompanyUrl] = useState('')
  const [loading, setLoading] = useState(false)
  const [companyLoading, setCompanyLoading] = useState(false)
  const [error, setError] = useState(null)
  const [companyError, setCompanyError] = useState(null)
  const [result, setResult] = useState(null)
  const [companyResult, setCompanyResult] = useState(null)

  async function handleSubmit(e) {
    e.preventDefault()
    setError(null)
    setResult(null)

    if (!description.trim()) {
      setError('A job description is required.')
      return
    }

    setLoading(true)
    try {
      const data = await detectFakeJob(description)
      setResult(data)
    } catch (err) {
      setError(
        err.message ||
          'Could not reach the detection service. Is the backend running?'
      )
    } finally {
      setLoading(false)
    }
  }

  async function handleCompanyLookup(e) {
    e.preventDefault()
    setCompanyError(null)
    setCompanyResult(null)

    if (!companyUrl.trim()) {
      setCompanyError('A company URL is required.')
      return
    }

    setCompanyLoading(true)
    try {
      const data = await companyResearch(companyUrl)
      setCompanyResult(data)
    } catch (err) {
      setCompanyError(
        err.message ||
          'Could not research this company URL. Check the site and try again.'
      )
    } finally {
      setCompanyLoading(false)
    }
  }

  function handleClear() {
    setDescription('')
    setCompanyUrl('')
    setError(null)
    setCompanyError(null)
    setResult(null)
    setCompanyResult(null)
  }

  return (
    <div>
      <div className="analysis-layout">
        <form onSubmit={handleCompanyLookup} className="field research-card">
          <div className="field-heading">
            <label htmlFor="companyUrl">Company website URL</label>
          </div>
          <div className="url-row">
            <input
              id="companyUrl"
              name="companyUrl"
              type="url"
              placeholder="https://company.com"
              value={companyUrl}
              onChange={(e) => setCompanyUrl(e.target.value)}
            />
            <button
              type="submit"
              className="submit-btn url-submit"
              disabled={companyLoading}
            >
              {companyLoading ? 'Researching...' : 'Research company'}
            </button>
          </div>
          <p className="field-note">
            Pull a quick website snapshot before reviewing the posting. It
            helps you compare the job post with the company&apos;s public
            identity, contact details, LinkedIn, and careers links.
          </p>
          {companyError && <div className="error-banner">{companyError}</div>}
        </form>

        <form onSubmit={handleSubmit} className="analysis-layout">
          <div className="field">
            <div className="field-heading">
              <label htmlFor="description">Job description</label>
              <button
                type="button"
                className="ghost-btn"
                onClick={() => setDescription(sampleDescription)}
              >
                Load sample scam post
              </button>
            </div>
            <textarea
              id="description"
              name="description"
              placeholder="Paste the full job description exactly as you received it..."
              value={description}
              onChange={(e) => setDescription(e.target.value)}
            />
            <p className="field-note">
              Keep salary, links, emails, title, and suspicious wording in the
              same block of text so the detector can score it together.
            </p>
          </div>

          {error && <div className="error-banner">{error}</div>}

          <div className="action-row">
            <button
              type="button"
              className="ghost-btn"
              onClick={handleClear}
              disabled={loading || companyLoading}
            >
              Clear
            </button>
            <button type="submit" className="submit-btn" disabled={loading}>
              {loading ? 'Analyzing...' : 'Analyze posting'}
            </button>
          </div>
        </form>
      </div>

      {companyResult && <CompanyResearchReport result={companyResult} />}
      {result && <ResultReport result={result} />}
    </div>
  )
}
