import React from 'react'
import RiskMeter from './RiskMeter'
import RiskIndicatorList from './RiskIndicatorList'
import SafetyGuidance from './SafetyGuidance'
import ModelInfoBadge from './ModelInfoBadge'
import CombinedAssessmentCard from './CombinedAssessmentCard'
import OfficialVerificationCard from './OfficialVerificationCard'

/**
 * RiskResult - Complete display of phishing risk assessment & official verification
 * - Explicitly prevents rendering suspicious URLs as clickable hyperlinks
 * - Synthesizes ML risk score and official registry evidence
 * - Provides accessible color + icon + text indicators
 * - Provides easy "Scan Another URL" reset action
 */
export default function RiskResult({ result, onReset, onStartRecovery }) {
  if (!result) return null

  const {
    hostname,
    phishing_probability = 0.0,
    risk_level = 'low',
    model_name,
    model_version,
    risk_indicators = [],
    verification_status = 'unknown_hostname',
    official_verification = null,
    combined_assessment = null,
    disclaimer,
  } = result

  return (
    <div className="bg-slate-900/90 border border-slate-800 rounded-xl sm:rounded-2xl p-4 sm:p-6 lg:p-8 shadow-2xl space-y-5 sm:space-y-6 relative overflow-hidden">
      {/* Decorative gradient glow */}
      <div className={`absolute top-0 right-0 transform translate-x-8 -translate-y-8 w-56 h-56 rounded-full blur-3xl pointer-events-none ${
        risk_level === 'high' ? 'bg-rose-500/10' : (risk_level === 'suspicious' ? 'bg-amber-500/10' : 'bg-emerald-500/10')
      }`} />

      {/* Header: Target Hostname & Action Buttons */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 border-b border-slate-800 pb-4">
        <div className="min-w-0">
          <span className="text-[11px] font-semibold uppercase tracking-wider text-slate-400 block">
            Target Hostname Evaluated
          </span>
          {/* Displayed as non-clickable plain text code block for security */}
          <div className="mt-1 flex items-center gap-2 max-w-full">
            <span className="p-1 rounded bg-slate-950 border border-slate-800 text-slate-400 shrink-0">
              <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M21 12a9 9 0 01-9 9m9-9a9 9 0 00-9-9m9 9H3m9 9a9 9 0 01-9-9m9 9c1.657 0 3-4.03 3-9s-1.343-9-3-9m0 18c-1.657 0-3-4.03-3-9s1.343-9 3-9" />
              </svg>
            </span>
            <code className="text-sm sm:text-base font-mono font-bold text-white bg-slate-950/90 px-2.5 py-1 rounded-lg border border-slate-800 break-all select-all">
              {hostname || 'Unknown Hostname'}
            </code>
          </div>
          <p className="text-[11px] text-slate-400 mt-1">
            Suspicious URLs are strictly displayed as plain text and never rendered as clickable links.
          </p>
        </div>

        {/* Action Buttons: Recovery Plan & Scan Another */}
        <div className="flex flex-col sm:flex-row items-stretch sm:items-center gap-2 shrink-0">
          {onStartRecovery && (
            <button
              onClick={() => onStartRecovery({
                url: hostname,
                service: official_verification?.matched_service?.service_id || null,
              })}
              className="inline-flex items-center justify-center gap-2 px-4 py-2.5 rounded-lg bg-cyan-600 hover:bg-cyan-500 active:bg-cyan-700 text-xs sm:text-sm font-bold text-white transition shadow-md cursor-pointer min-h-[44px]"
            >
              <svg className="w-4 h-4 text-white shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2.2" d="M9 12l2 2 4-4m5.618-4.016A11.955 11.955 0 0112 2.944a11.955 11.955 0 01-8.618 3.04A12.02 12.02 0 003 9c0 5.591 3.824 10.29 9 11.622 5.176-1.332 9-6.03 9-11.622 0-1.042-.133-2.052-.382-3.016z" />
              </svg>
              <span>Start Recovery Plan</span>
            </button>
          )}

          <button
            onClick={onReset}
            className="w-full sm:w-auto inline-flex items-center justify-center gap-2 px-4 py-2.5 rounded-lg bg-slate-800 hover:bg-slate-700 active:bg-slate-600 text-xs sm:text-sm font-semibold text-slate-200 transition border border-slate-700 hover:border-slate-600 shrink-0 cursor-pointer min-h-[44px] shadow-sm"
            aria-label="Scan another URL"
          >
            <svg className="w-4 h-4 text-cyan-400 shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2.2" d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15" />
            </svg>
            <span>Scan Another URL</span>
          </button>
        </div>
      </div>

      {/* 1. Combined Assessment Verdict Card */}
      {combined_assessment && (
        <CombinedAssessmentCard assessment={combined_assessment} />
      )}

      {/* 2. Official Government Service Verification Card */}
      {official_verification && (
        <OfficialVerificationCard verification={official_verification} />
      )}

      {/* 3. Visual Machine Learning Risk Gauge */}
      <RiskMeter probability={phishing_probability} riskLevel={risk_level} />

      {/* 4. Actionable Citizen Safety Guidance */}
      <SafetyGuidance riskLevel={risk_level} />

      {/* 5. Observed Lexical Indicators */}
      <RiskIndicatorList indicators={risk_indicators} />

      {/* 6. Model Transparency & Verification Boundary */}
      <ModelInfoBadge
        modelName={model_name}
        modelVersion={model_version}
        verificationStatus={verification_status}
        disclaimer={disclaimer}
      />
    </div>
  )
}
