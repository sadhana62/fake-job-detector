// Minimal mock backend so you can test the frontend right away.
// Run with: node mock-server.js
// This is NOT your real ML backend -- just a stand-in that returns
// a fake response with the same shape your real backend should use.

import http from 'http'

const PORT = 8000

function analyze(payload) {
  const { title = '', salary = '', description = '' } = payload
  const flags = []
  let score = 10

  const lowerDesc = description.toLowerCase()

  if (/\$\d{2,3}[,.]?\d{3}.*(hour|hr)/i.test(salary)) {
    flags.push({ text: 'Unusually high hourly pay listed.', severity: 'high' })
    score += 35
  }

  if (lowerDesc.includes('no experience') && /\$\d/.test(salary)) {
    flags.push({
      text: 'No experience required combined with a stated salary is a common scam pattern.',
      severity: 'medium',
    })
    score += 20
  }

  if (lowerDesc.includes('gmail.com') || lowerDesc.includes('whatsapp')) {
    flags.push({
      text: 'Contact requested through a personal email or messaging app instead of a company channel.',
      severity: 'high',
    })
    score += 25
  }

  if (lowerDesc.includes('processing fee') || lowerDesc.includes('starter kit')) {
    flags.push({
      text: 'Mentions an upfront fee or starter kit purchase, which legitimate employers do not require.',
      severity: 'high',
    })
    score += 30
  }

  if (!title.trim()) {
    flags.push({ text: 'Job title is missing or very vague.', severity: 'low' })
    score += 5
  }

  score = Math.min(score, 96)
  const label = score >= 50 ? 'fake' : 'real'

  if (flags.length === 0) {
    score = 12
  }

  return { label, confidence: score, flags }
}

const server = http.createServer((req, res) => {
  res.setHeader('Access-Control-Allow-Origin', '*')
  res.setHeader('Access-Control-Allow-Methods', 'POST, OPTIONS')
  res.setHeader('Access-Control-Allow-Headers', 'Content-Type')

  if (req.method === 'OPTIONS') {
    res.writeHead(204)
    res.end()
    return
  }

  if (req.method === 'POST' && req.url === '/api/detect') {
    let body = ''
    req.on('data', (chunk) => (body += chunk))
    req.on('end', () => {
      try {
        const payload = JSON.parse(body || '{}')
        const result = analyze(payload)
        res.writeHead(200, { 'Content-Type': 'application/json' })
        res.end(JSON.stringify(result))
      } catch (err) {
        res.writeHead(400, { 'Content-Type': 'application/json' })
        res.end(JSON.stringify({ error: 'Invalid request body' }))
      }
    })
    return
  }

  res.writeHead(404, { 'Content-Type': 'application/json' })
  res.end(JSON.stringify({ error: 'Not found' }))
})

server.listen(PORT, () => {
  console.log(`Mock backend listening on http://localhost:${PORT}`)
})
