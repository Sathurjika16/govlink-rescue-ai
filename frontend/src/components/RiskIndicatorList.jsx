import React from 'react'

/**
 * RiskIndicatorList - Lists observed structural URL characteristics
 * Emphasizes that observed characteristics are not definitive proof of phishing.
 */
export default function RiskIndicatorList({ indicators = [] }) {
  const hasIndicators = Array.isArray(indicators) && indicators.length > 0

  return (
    <div className="bg-slate-950/60 rounded-xl p-4 sm:p-5 border border-slate-800 space-y-3">
      <div className="flex items-center justify-between">
        <h3 className="text-xs sm:text-sm font-bold text-white flex items-center gap-2">
          <span>Observed URL Characteristics</span>
          <span className="px-1.5 py-0.2 text-[10px] font-mono rounded bg-slate-800 text-slate-300">
            {hasIndicators ? indicators.length : 0}
          </span>
        </h3>
        <span className="text-[11px] text-slate-400">Lexical Analysis</span>
      </div>

      {hasIndicators ? (
        <ul className="space-y-2">
          {indicators.map((indicator, index) => (
            <li
              key={index}
              className="flex items-start gap-2.5 text-xs text-slate-300 bg-slate-900/70 p-2.5 rounded-lg border border-slate-800/80 leading-relaxed"
            >
              <svg className="w-4 h-4 text-amber-400 shrink-0 mt-0.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M13 16h-1v-4h-1m1-4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
              </svg>
              <span>{indicator}</span>
            </li>
          ))}
        </ul>
      ) : (
        <div className="p-3 rounded-lg bg-slate-900/50 border border-slate-800/60 text-xs text-slate-400 flex items-center gap-2">
          <svg className="w-4 h-4 text-emerald-400 shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M5 13l4 4L19 7" />
          </svg>
          <span>No suspicious structural anomalies (IP hostname, unusual keywords, punycode, or excessive subdomains) detected.</span>
        </div>
      )}

      {/* Required Explainability Boundary Notice */}
      <div className="p-2.5 rounded-lg bg-blue-950/30 border border-blue-900/40 text-[11px] text-blue-300/80 leading-relaxed flex items-start gap-2">
        <span className="font-semibold text-blue-300 shrink-0">Note:</span>
        <span>
          Individual URL characteristics reflect observable patterns and do not alone prove malicious intent or explain the model&apos;s decision. Predictions are based on the combined interaction of 18 pre-visit features.
        </span>
      </div>
    </div>
  )
}
