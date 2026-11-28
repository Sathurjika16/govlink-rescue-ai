/**
 * GovLink Rescue AI - Frontend API Service Module
 * Team TriNex | InnovaX Agentic AI Competition
 * 
 * Handles all HTTP communication with the FastAPI backend.
 * Uses environment variable VITE_API_BASE_URL with safe fallback.
 */

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000'
const REQUEST_TIMEOUT_MS = 10000

/**
 * Checks the operational health of the FastAPI backend.
 * @returns {Promise<{healthy: boolean, data?: object, error?: string}>}
 */
export async function checkBackendHealth() {
  const controller = new AbortController()
  const timer = setTimeout(() => controller.abort(), REQUEST_TIMEOUT_MS)

  try {
    const response = await fetch(`${API_BASE_URL}/api/v1/health`, {
      method: 'GET',
      headers: { 'Accept': 'application/json' },
      signal: controller.signal,
    })

    if (!response.ok) {
      throw new Error(`HTTP Error: ${response.status}`)
    }

    const data = await response.json()
    return { healthy: data.status === 'healthy', data, error: null }
  } catch (err) {
    let errorMsg = 'Unable to connect to backend server'
    if (err.name === 'AbortError') {
      errorMsg = 'Backend connection timed out (10s)'
    } else if (err.message) {
      errorMsg = err.message
    }
    return { healthy: false, data: null, error: errorMsg }
  } finally {
    clearTimeout(timer)
  }
}

/**
 * Checks machine learning model readiness probe.
 * @returns {Promise<{ready: boolean, data?: object, error?: string}>}
 */
export async function checkModelReadiness() {
  const controller = new AbortController()
  const timer = setTimeout(() => controller.abort(), REQUEST_TIMEOUT_MS)

  try {
    const response = await fetch(`${API_BASE_URL}/api/v1/scan-url/readiness`, {
      method: 'GET',
      headers: { 'Accept': 'application/json' },
      signal: controller.signal,
    })

    if (!response.ok) {
      const errData = await response.json().catch(() => ({}))
      return {
        ready: false,
        data: null,
        error: errData.detail?.error || `Model unavailable (Status ${response.status})`,
      }
    }

    const data = await response.json()
    return { ready: data.ready === true, data, error: null }
  } catch (err) {
    return {
      ready: false,
      data: null,
      error: err.name === 'AbortError' ? 'Readiness probe timed out' : 'Backend offline',
    }
  } finally {
    clearTimeout(timer)
  }
}

/**
 * Checks official government services registry status.
 * @returns {Promise<{ready: boolean, data?: object, error?: string}>}
 */
export async function checkRegistryStatus() {
  const controller = new AbortController()
  const timer = setTimeout(() => controller.abort(), REQUEST_TIMEOUT_MS)

  try {
    const response = await fetch(`${API_BASE_URL}/api/v1/registry/status`, {
      method: 'GET',
      headers: { 'Accept': 'application/json' },
      signal: controller.signal,
    })

    if (!response.ok) {
      return { ready: false, data: null, error: `Registry unavailable (${response.status})` }
    }

    const data = await response.json()
    return { ready: data.ready === true, data, error: null }
  } catch {
    return { ready: false, data: null, error: 'Registry offline' }
  } finally {
    clearTimeout(timer)
  }
}

/**
 * Retrieves the list of official government services for UI claim dropdowns.
 * @returns {Promise<Array<object>>}
 */
export async function getOfficialServices() {
  try {
    const response = await fetch(`${API_BASE_URL}/api/v1/registry/services`, {
      method: 'GET',
      headers: { 'Accept': 'application/json' },
    })
    if (!response.ok) return []
    return await response.json()
  } catch {
    return []
  }
}

/**
 * Submits a URL and optional service claims for dual ML and registry evaluation.
 * 
 * @param {string} url - Target URL to analyze
 * @param {string|null} claimedService - Optional claimed service ID
 * @param {string|null} claimedPaymentMethod - Optional claimed payment method
 * @returns {Promise<object>} API Scan Response object
 * @throws {Error} User-facing error message
 */
export async function scanURL(url, claimedService = null, claimedPaymentMethod = null) {
  if (!url || !url.trim()) {
    throw new Error('Please enter a URL to scan.')
  }

  const cleanUrl = url.trim()
  if (cleanUrl.length > 2048) {
    throw new Error('The entered URL exceeds the maximum allowed length of 2048 characters.')
  }

  const payload = { url: cleanUrl }
  if (claimedService && claimedService.trim()) {
    payload.claimed_service = claimedService.trim()
  }
  if (claimedPaymentMethod && claimedPaymentMethod.trim()) {
    payload.claimed_payment_method = claimedPaymentMethod.trim()
  }

  const controller = new AbortController()
  const timer = setTimeout(() => controller.abort(), REQUEST_TIMEOUT_MS)

  try {
    const response = await fetch(`${API_BASE_URL}/api/v1/scan-url`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Accept': 'application/json',
      },
      body: JSON.stringify(payload),
      signal: controller.signal,
    })

    if (!response.ok) {
      const errorBody = await response.json().catch(() => null)
      let message = `Scan failed with status ${response.status}.`

      if (response.status === 422 && errorBody?.detail) {
        if (Array.isArray(errorBody.detail)) {
          message = errorBody.detail.map(d => d.msg || 'Invalid URL syntax').join('. ')
        } else if (typeof errorBody.detail === 'string') {
          message = errorBody.detail
        }
      } else if (response.status === 503) {
        message = 'The phishing detection model is currently initializing or unavailable. Please try again in a few moments.'
      } else if (errorBody?.detail) {
        message = typeof errorBody.detail === 'string' ? errorBody.detail : JSON.stringify(errorBody.detail)
      }

      throw new Error(message)
    }

    const data = await response.json()
    return data
  } catch (err) {
    if (err.name === 'AbortError') {
      throw new Error('Scan request timed out. Please check if the backend server is responding.')
    }
    if (err.message.includes('Failed to fetch') || err.message.includes('NetworkError')) {
      throw new Error('Backend server is offline. Please start FastAPI at http://127.0.0.1:8000.')
    }
    throw err
  } finally {
    clearTimeout(timer)
  }
}
