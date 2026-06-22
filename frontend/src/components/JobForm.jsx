import { useState } from 'react'
import { detectFakeJob } from '../api/detectFakeJob'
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
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)
  const [result, setResult] = useState(null)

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

  function handleClear() {
    setDescription('')
    setError(null)
    setResult(null)
  }

  return (
    <div>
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
            The backend currently analyzes one raw description field, so keep
            salary, links, emails, title, and suspicious wording in the same
            block of text.
          </p>
        </div>

        {error && <div className="error-banner">{error}</div>}

        <div className="action-row">
          <button
            type="button"
            className="ghost-btn"
            onClick={handleClear}
            disabled={loading}
          >
            Clear
          </button>
          <button type="submit" className="submit-btn" disabled={loading}>
            {loading ? 'Analyzing...' : 'Analyze posting'}
          </button>
        </div>
      </form>

      {result && <ResultReport result={result} />}
    </div>
  )
}
