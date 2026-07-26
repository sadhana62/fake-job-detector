const BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000'

export async function companyResearch(url) {
  const response = await fetch(`${BASE_URL}/api/company-research`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({ url }),
  })

  if (!response.ok) {
    let message = `Request failed with status ${response.status}`

    try {
      const errorData = await response.json()
      message = errorData.detail || message
    } catch {
      const fallback = await response.text().catch(() => '')
      message = fallback || message
    }

    throw new Error(message)
  }

  return response.json()
}
