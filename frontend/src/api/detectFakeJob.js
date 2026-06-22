const BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000'

export async function detectFakeJob(description) {
  const response = await fetch(`${BASE_URL}/api/detect`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({ description }),
  })

  if (!response.ok) {
    const message = await response.text().catch(() => '')
    throw new Error(message || `Request failed with status ${response.status}`)
  }

  return response.json()
}
