import React from 'react'

/**
 * SafetyGuidance - Actionable citizen instructions tailored to risk tier
 */
export default function SafetyGuidance({ riskLevel = 'low' }) {
  if (riskLevel === 'high') {
    return (
      <div className="bg-rose-950/40 border border-rose-800/80 rounded-xl p-4 sm:p-5 space-y-3">
        <div className="flex items-center gap-2 text-rose-300 font-bold text-sm sm:text-base">
          <svg className="w-5 h-5 text-rose-400 shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2.2" d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z" />
          </svg>
          <span>Immediate Safety Advisory: High Impersonation Risk</span>
        </div>
        <ul className="text-xs text-rose-200/90 space-y-2 list-disc list-inside leading-relaxed">
          <li><strong>Do NOT open this link</strong> or enter personal details on the target website.</li>
          <li><strong>Never enter your National Identity Card (NIC) number</strong>, full banking passwords, PINs, or SMS OTPs.</li>
          <li>Official Sri Lankan traffic fines or government payments are settled exclusively via verified <strong>.gov.lk</strong> portals or bank branches.</li>
          <li>If you have already entered payment card information, contact your bank immediately to freeze the card.</li>
        </ul>
      </div>
    )
  }

  if (riskLevel === 'suspicious') {
    return (
      <div className="bg-amber-950/40 border border-amber-800/80 rounded-xl p-4 sm:p-5 space-y-3">
        <div className="flex items-center gap-2 text-amber-300 font-bold text-sm sm:text-base">
          <svg className="w-5 h-5 text-amber-400 shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M12 8v4m0 4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
          </svg>
          <span>Caution Advised: Ambiguous Scam Indicators</span>
        </div>
        <ul className="text-xs text-amber-200/90 space-y-2 list-disc list-inside leading-relaxed">
          <li>This link displays atypical URL structure. Do not trust unexpected SMS or WhatsApp payment reminders.</li>
          <li>Verify the genuine government organization website directly through official directories (e.g. <strong>www.gov.lk</strong> or call <strong>1919</strong>).</li>
          <li>Inspect the address bar carefully to ensure the domain matches the true government agency before submitting any form.</li>
        </ul>
      </div>
    )
  }

  // Low Risk
  return (
    <div className="bg-emerald-950/30 border border-emerald-800/70 rounded-xl p-4 sm:p-5 space-y-3">
      <div className="flex items-center gap-2 text-emerald-300 font-bold text-sm sm:text-base">
        <svg className="w-5 h-5 text-emerald-400 shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M9 12l2 2 4-4m5.618-4.016A11.955 11.955 0 0112 2.944a11.955 11.955 0 01-8.618 3.04A12.02 12.02 0 003 9c0 5.591 3.824 10.29 9 11.622 5.176-1.332 9-6.03 9-11.622 0-1.042-.133-2.052-.382-3.016z" />
        </svg>
        <span>Low Phishing Risk Detected</span>
      </div>
      <p className="text-xs text-emerald-200/90 leading-relaxed">
        The machine learning model detected lower risk based on URL-only structural features.
      </p>
      <div className="text-[11px] text-emerald-300/80 bg-emerald-950/50 p-2 rounded-lg border border-emerald-900/60 leading-relaxed">
        <strong>Important Safety Notice:</strong> An estimated low probability does not guarantee website safety or the legitimacy of a requested payment. Attackers may compromise legitimate infrastructure. Always confirm requesting entities independently.
      </div>
    </div>
  )
}
