import { useState } from 'react'
import { detectFakeJob } from '../api/detectFakeJob'
import ResultReport from './ResultReport'

const initialForm = {
  title: '',
  company: '',
  salary: '',
  description: '',
}

export default function JobForm() {
  const [form, setForm] = useState(initialForm)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)
  const [result, setResult] = useState(null)

  function handleChange(e) {
    const { name, value } = e.target
    setForm((prev) => ({ ...prev, [name]: value }))
  }

  async function handleSubmit(e) {
    e.preventDefault()
    setError(null)
    setResult(null)

    if (!form.title.trim() || !form.description.trim()) {
      setError('Title and description are required.')
      return
    }

    setLoading(true)
    try {
      const data = await detectFakeJob(form)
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

  return (
    <div>
      <p className="eyebrow">Job posting intake</p>
      <h1>Fake job detector</h1>
      <p className="subtitle">
        Paste in the details of a job posting below to check it for common
        signs of fraud.
      </p>

      <form onSubmit={handleSubmit}>
        <div className="row-2">
          <div className="field">
            <label htmlFor="title">Job title</label>
            <input
              id="title"
              name="title"
              type="text"
              placeholder="e.g. Senior Data Entry Clerk"
              value={form.title}
              onChange={handleChange}
            />
          </div>
          <div className="field">
            <label htmlFor="company">Company name</label>
            <input
              id="company"
              name="company"
              type="text"
              placeholder="e.g. Acme Logistics LLC"
              value={form.company}
              onChange={handleChange}
            />
          </div>
        </div>

        <div className="field">
          <label htmlFor="salary">Salary / pay offered</label>
          <input
            id="salary"
            name="salary"
            type="text"
            placeholder="e.g. $45,000 - $50,000 per year"
            value={form.salary}
            onChange={handleChange}
          />
        </div>

        <div className="field">
          <label htmlFor="description">Job description</label>
          <textarea
            id="description"
            name="description"
            placeholder="Paste the full job description text here..."
            value={form.description}
            onChange={handleChange}
          />
        </div>

        {error && <div className="error-banner">{error}</div>}

        <button type="submit" className="submit-btn" disabled={loading}>
          {loading ? 'Scanning...' : 'Scan posting'}
        </button>
      </form>

      {result && <ResultReport result={result} />}
    </div>
  )
}
