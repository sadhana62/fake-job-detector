import JobForm from './components/JobForm'

export default function App() {
  return (
    <main className="app-shell">
      <section className="hero-card">
        <p className="eyebrow">Fraud Screening Console</p>
        <h1>Fake job detector</h1>
        <p className="subtitle">
          Research a company from its website first, then compare the job post
          against the company&apos;s real web presence, contact details, and
          scam signals in one place.
        </p>
        <JobForm />
      </section>
    </main>
  )
}
