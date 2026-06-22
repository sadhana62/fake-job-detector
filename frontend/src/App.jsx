import JobForm from './components/JobForm'

export default function App() {
  return (
    <main className="app-shell">
      <section className="hero-card">
        <p className="eyebrow">Fraud Screening Console</p>
        <h1>Fake job detector</h1>
        <p className="subtitle">
          Paste any job description and review the backend&apos;s extracted
          company details, matched scam signals, and overall suspicion score in
          one pass.
        </p>
        <JobForm />
      </section>
    </main>
  )
}
