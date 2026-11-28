import React from 'react'

/**
 * CombinedAssessmentCard - Unified verdict synthesizing ML score and Official Registry evidence
 * Uses careful, precise citizen language as required.
 */
export default function CombinedAssessmentCard({ assessment }) {
  if (!assessment) return null

  const {
    verdict_category = 'unverified_hostname_low_ml',
    verdict_title,
    explanation,
    recommended_action,
  } = assessment

  const config = {
    procedural_conflict: {
      bg: 'bg-rose-950/40 border-rose-800/80',
      titleColor: 'text-rose-300',
      badge: 'bg-rose-950 text-rose-300 border-rose-800',
      icon: (
        <svg className="w-5 h-5 text-rose-400 shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2.2" d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z" />
        </svg>
      ),
    },
    high_risk_unverified: {
      bg: 'bg-rose-950/40 border-rose-800/80',
      titleColor: 'text-rose-300',
      badge: 'bg-rose-950 text-rose-300 border-rose-800',
      icon: (
        <svg className="w-5 h-5 text-rose-400 shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2.2" d="M12 8v4m0 4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
        </svg>
      ),
    },
    verified_portal_anomaly_warning: {
      bg: 'bg-amber-950/40 border-amber-800/80',
      titleColor: 'text-amber-300',
      badge: 'bg-amber-950 text-amber-300 border-amber-800',
      icon: (
        <svg className="w-5 h-5 text-amber-400 shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z" />
        </svg>
      ),
    },
    verified_portal_low_risk: {
      bg: 'bg-emerald-950/30 border-emerald-800/70',
      titleColor: 'text-emerald-300',
      badge: 'bg-emerald-950 text-emerald-300 border-emerald-800',
      icon: (
        <svg className="w-5 h-5 text-emerald-400 shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M9 12l2 2 4-4m5.618-4.016A11.955 11.955 0 0112 2.944a11.955 11.955 0 01-8.618 3.04A12.02 12.02 0 003 9c0 5.591 3.824 10.29 9 11.622 5.176-1.332 9-6.03 9-11.622 0-1.042-.133-2.052-.382-3.016z" />
        </svg>
      ),
    },
    verification_incomplete: {
      bg: 'bg-amber-950/30 border-amber-800/60',
      titleColor: 'text-amber-300',
      badge: 'bg-amber-950 text-amber-300 border-amber-800',
      icon: (
        <svg className="w-5 h-5 text-amber-400 shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M13 16h-1v-4h-1m1-4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
        </svg>
      ),
    },
    unverified_hostname_low_ml: {
      bg: 'bg-slate-900/90 border-slate-700/80',
      titleColor: 'text-slate-200',
      badge: 'bg-slate-800 text-slate-300 border-slate-700',
      icon: (
        <svg className="w-5 h-5 text-cyan-400 shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M13 16h-1v-4h-1m1-4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
        </svg>
      ),
    },
  }[verdict_category] || {
    bg: 'bg-slate-900/90 border-slate-800',
    titleColor: 'text-slate-200',
    badge: 'bg-slate-800 text-slate-300 border-slate-700',
    icon: null,
  }

  return (
    <div className={`rounded-xl p-4 sm:p-5 border ${config.bg} space-y-3`}>
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 border-b border-slate-800/60 pb-2.5">
        <div className="flex items-center gap-2">
          {config.icon}
          <h3 className={`font-bold text-sm sm:text-base ${config.titleColor}`}>
            {verdict_title}
          </h3>
        </div>
        <span className={`self-start sm:self-auto px-2 py-0.5 rounded text-[11px] font-semibold border ${config.badge}`}>
          Combined Verdict
        </span>
      </div>

      <p className="text-xs text-slate-300 leading-relaxed">
        {explanation}
      </p>

      {/* Actionable Next Step Box */}
      <div className="p-3 rounded-lg bg-slate-950/80 border border-slate-800/80 space-y-1">
        <span className="text-[11px] font-bold text-cyan-400 uppercase tracking-wider block">
          Recommended Citizen Action:
        </span>
        <p className="text-xs text-slate-200 leading-relaxed font-medium">
          {recommended_action}
        </p>
      </div>
    </div>
  )
}
