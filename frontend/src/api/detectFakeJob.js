// Central place for all backend communication.
// Change BASE_URL to wherever your backend ends up running.

const BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000'

/**
 * Sends job posting data to the backend for fake-job classification.
 *
 * Expected request body:
 * {
 *   title: string,
 *   company: string,
 *   salary: string,
 *   description: string
 * }
 *
 * Expected response body:
 * {
 *   label: "real" | "fake",
 *   confidence: number,       // 0-100
 *   flags: [
 *     { text: string, severity: "high" | "medium" | "low" }
 *   ]
 * }
 */
export async function detectFakeJob(payload) {
  const response = await fetch(`${BASE_URL}/api/detect`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify(payload),
  })

  if (!response.ok) {
    const message = await response.text().catch(() => '')
    throw new Error(
      message || `Request failed with status ${response.status}`
    )
  }

  return response.json()
}
