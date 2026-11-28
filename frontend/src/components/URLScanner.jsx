import React, { useState } from 'react'
import { scanURL } from '../services/api'
import RiskResult from './RiskResult'
import ServiceClaimSelector from './ServiceClaimSelector'

/**
 * URLScanner - Core interactive URL scanning & evidence verification card
 * - Manages user input, service claims, API request state, and result display
 * - Protects against duplicate concurrent requests
 * - Never opens or connects to suspicious URLs
 */
export default function URLScanner({ onStartRecovery }) {
  const [url, setUrl] = useState('')
  const [claimedService, setClaimedService] = useState('')
  const [claimedPaymentMethod, setClaimedPaymentMethod] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)
  const [result, setResult] = useState(null)

  // Realistic Sri Lankan scenarios for judges and users
  const sampleScenarios = [
    {
      label: 'Fake GovPay Fine (Crypto Scam)',
      url: 'http://govpay-trafficfines-online.com/pay',
      service: 'govpay_traffic_fines',
      payment: 'cryptocurrency',
    },
    {
      label: 'Fake Police SMS (Personal Transfer Scam)',
      url: 'http://srilanka-police-fine-settlement.info/notice?id=94827',
      service: 'sl_police_portal',
      payment: 'personal_bank_transfer',
    },
    {
      label: 'Official GovPay (LankaPay Verified)',
      url: 'https://www.govpay.lk',
      service: 'govpay_traffic_fines',
      payment: 'lankapay',
    },
    {
      label: 'Official Police Portal',
      url: 'https://www.police.lk',
      service: 'sl_police_portal',
      payment: '',
    },
    {
      label: 'Official DMT Portal',
      url: 'https://dmt.gov.lk',
      service: 'dmt_vehicle_services',
      payment: '',
    },
  ]

  const handleScan = async (e) => {
    if (e) e.preventDefault()
    if (loading) return // Prevent duplicate concurrent requests

    setError(null)
    const cleanUrl = url.trim()

    if (!cleanUrl) {
      setError('Please enter a URL to scan.')
      return
    }

    if (cleanUrl.length > 2048) {
      setError('URL exceeds maximum permitted length of 2048 characters.')
      return
    }

    setLoading(true)

    try {
      const data = await scanURL(cleanUrl, claimedService, claimedPaymentMethod)
      setResult(data)
    } catch (err) {
      setError(err.message || 'Unable to complete scan. Please try again.')
      setResult(null)
    } finally {
      setLoading(false)
    }
  }

  const handleReset = () => {
    setResult(null)
    setError(null)
    setUrl('')
    setClaimedService('')
    setClaimedPaymentMethod('')
  }

  const handleSelectSample = (sample) => {
    setUrl(sample.url)
    setClaimedService(sample.service || '')
    setClaimedPaymentMethod(sample.payment || '')
    setError(null)
  }

  return (
    <section aria-labelledby="scanner-heading" className="space-y-6">
      {/* If result is ready, display the RiskResult card */}
      {result ? (
        <RiskResult result={result} onReset={handleReset} onStartRecovery={onStartRecovery} />
      ) : (
        /* Active Scanner Input Card */
        <div className="bg-slate-900/90 border border-slate-800 rounded-xl sm:rounded-2xl p-4 sm:p-6 lg:p-8 shadow-xl relative overflow-hidden">
          <div className="absolute top-0 right-0 transform translate-x-8 -translate-y-8 w-48 h-48 bg-cyan-500/10 rounded-full blur-3xl pointer-events-none" />

          <div className="border-b border-slate-800 pb-4 sm:pb-5">
            <h2 id="scanner-heading" className="text-lg sm:text-xl font-bold text-white flex items-center gap-2">
              <svg className="w-5 h-5 text-cyan-400 shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2.2" d="M9 12l2 2 4-4m5.618-4.016A11.955 11.955 0 0112 2.944a11.955 11.955 0 01-8.618 3.04A12.02 12.02 0 003 9c0 5.591 3.824 10.29 9 11.622 5.176-1.332 9-6.03 9-11.622 0-1.042-.133-2.052-.382-3.016z" />
              </svg>
              <span>Phishing URL Scanner &amp; Official Service Verifier</span>
            </h2>
            <p className="text-xs sm:text-sm text-slate-400 mt-1 leading-relaxed">
              Analyze suspicious links received via SMS, WhatsApp, or email. The scanner evaluates lexical phishing anomalies and cross-checks official Sri Lankan government registries 100% offline.
            </p>
          </div>

          <form onSubmit={handleScan} className="mt-5 sm:mt-6 space-y-4">
            <div>
              <label htmlFor="url-input" className="block text-xs font-semibold uppercase tracking-wider text-slate-300 mb-1.5">
                Target URL to Inspect
              </label>
              <div className="relative">
                <div className="absolute inset-y-0 left-0 pl-3.5 flex items-center pointer-events-none text-slate-500">
                  <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M13.828 10.172a4 4 0 00-5.656 0l-4 4a4 4 0 105.656 5.656l1.102-1.101m-.758-4.899a4 4 0 005.656 0l4-4a4 4 0 00-5.656-5.656l-1.1 1.1" />
                  </svg>
                </div>
                <input
                  id="url-input"
                  type="text"
                  value={url}
                  onChange={(e) => {
                    setUrl(e.target.value)
                    if (error) setError(null)
                  }}
                  placeholder="e.g. http://govpay-trafficfines-online.com/pay"
                  disabled={loading}
                  maxLength={2048}
                  className="w-full pl-10 pr-10 py-3 rounded-lg bg-slate-950 border border-slate-700 hover:border-slate-600 focus:border-cyan-500 focus:ring-1 focus:ring-cyan-500 text-sm text-slate-100 placeholder-slate-500 outline-none transition disabled:opacity-60 font-mono"
                  aria-invalid={error ? 'true' : 'false'}
                  aria-describedby={error ? 'scan-error' : undefined}
                />
                {url && (
                  <button
                    type="button"
                    onClick={() => setUrl('')}
                    disabled={loading}
                    className="absolute inset-y-0 right-0 pr-3 flex items-center text-slate-400 hover:text-slate-200 transition cursor-pointer"
                    aria-label="Clear input"
                  >
                    <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M6 18L18 6M6 6l12 12" />
                    </svg>
                  </button>
                )}
              </div>
            </div>

            {/* Optional Service & Payment Method Claim Selector */}
            <ServiceClaimSelector
              claimedService={claimedService}
              setClaimedService={setClaimedService}
              claimedPaymentMethod={claimedPaymentMethod}
              setClaimedPaymentMethod={setClaimedPaymentMethod}
              disabled={loading}
            />

            {/* Error Message Alert */}
            {error && (
              <div
                id="scan-error"
                role="alert"
                className="p-3 bg-rose-950/40 border border-rose-900/80 rounded-lg text-rose-200 text-xs flex items-start gap-2"
              >
                <svg className="w-4 h-4 text-rose-400 shrink-0 mt-0.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M12 8v4m0 4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
                </svg>
                <div className="leading-relaxed">
                  <strong className="text-rose-100">Scan Error: </strong>
                  <span>{error}</span>
                </div>
              </div>
            )}

            {/* Actions: Scan Button */}
            <div className="flex flex-col sm:flex-row items-stretch sm:items-center justify-between gap-3 pt-1">
              <button
                type="submit"
                disabled={loading || !url.trim()}
                className="w-full sm:w-auto inline-flex items-center justify-center gap-2 px-6 py-3 rounded-lg bg-gradient-to-r from-cyan-500 to-blue-600 hover:from-cyan-400 hover:to-blue-500 active:from-cyan-600 active:to-blue-700 text-white font-bold text-sm transition shadow-lg shadow-cyan-500/25 disabled:opacity-50 disabled:pointer-events-none cursor-pointer min-h-[44px]"
              >
                {loading ? (
                  <>
                    <svg className="w-4 h-4 animate-spin text-white shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2.5" d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15" />
                    </svg>
                    <span>Evaluating ML Risk &amp; Official Registry...</span>
                  </>
                ) : (
                  <>
                    <svg className="w-4 h-4 text-white shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2.2" d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
                    </svg>
                    <span>Scan &amp; Verify URL</span>
                  </>
                )}
              </button>

              <span className="text-[11px] text-slate-400 text-center sm:text-right">
                100% offline analysis • Zero network calls to target host
              </span>
            </div>
          </form>

          {/* Quick Test Samples */}
          <div className="mt-6 pt-5 border-t border-slate-800 space-y-2">
            <span className="text-[11px] font-semibold text-slate-400 uppercase tracking-wider block">
              Test with Simulated Sri Lankan Scenarios:
            </span>
            <div className="flex flex-wrap gap-2">
              {sampleScenarios.map((sample, idx) => (
                <button
                  key={idx}
                  type="button"
                  onClick={() => handleSelectSample(sample)}
                  disabled={loading}
                  className="px-2.5 py-1.5 rounded-lg bg-slate-950 border border-slate-800 hover:border-cyan-800 text-[11px] text-slate-300 hover:text-cyan-300 transition cursor-pointer min-h-[36px]"
                >
                  {sample.label}
                </button>
              ))}
            </div>
          </div>
        </div>
      )}
    </section>
  )
}
