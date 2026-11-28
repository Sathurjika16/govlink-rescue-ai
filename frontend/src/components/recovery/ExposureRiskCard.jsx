import React from 'react'

export default function ExposureRiskCard({ assessment }) {
  if (!assessment) return null

  const {
    exposure_severity = 'UNKNOWN',
    recovery_urgency = 'ROUTINE',
    explanation,
    recommended_immediate_action,
    triggered_rules = [],
  } = assessment

  const severityConfigs = {
    CRITICAL: {
      badge: 'bg-rose-950 text-rose-300 border-rose-800',
      border: 'border-rose-800/80 bg-rose-950/20',
      label: 'Critical Exposure',
      icon: (
        <svg className="w-5 h-5 text-rose-400 shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2.2" d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z" />
        </svg>
      ),
    },
    HIGH: {
      badge: 'bg-amber-950 text-amber-300 border-amber-800',
      border: 'border-amber-800/80 bg-amber-950/20',
      label: 'High Exposure',
      icon: (
        <svg className="w-5 h-5 text-amber-400 shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2.2" d="M12 8v4m0 4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
        </svg>
      ),
    },
    MODERATE: {
      badge: 'bg-yellow-950 text-yellow-300 border-yellow-800',
      border: 'border-yellow-800/80 bg-yellow-950/20',
      label: 'Moderate Exposure',
      icon: (
        <svg className="w-5 h-5 text-yellow-400 shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M13 16h-1v-4h-1m1-4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
        </svg>
      ),
    },
    LOW: {
      badge: 'bg-cyan-950 text-cyan-300 border-cyan-800',
      border: 'border-cyan-800/60 bg-cyan-950/20',
      label: 'Low Exposure',
      icon: (
        <svg className="w-5 h-5 text-cyan-400 shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
        </svg>
      ),
    },
    NONE_REPORTED: {
      badge: 'bg-emerald-950 text-emerald-300 border-emerald-800',
      border: 'border-emerald-800/60 bg-emerald-950/20',
      label: 'No Direct Exposure Reported',
      icon: (
        <svg className="w-5 h-5 text-emerald-400 shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2.2" d="M5 13l4 4L19 7" />
        </svg>
      ),
    },
    UNKNOWN: {
      badge: 'bg-slate-800 text-slate-300 border-slate-700',
      border: 'border-slate-800 bg-slate-950/60',
      label: 'Uncertain Exposure',
      icon: (
        <svg className="w-5 h-5 text-slate-400 shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M8.228 9c.549-1.165 2.03-2 3.772-2 2.21 0 4 1.343 4 3 0 1.4-1.278 2.575-3.006 2.907-.542.104-.994.54-.994 1.093m0 3h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
        </svg>
      ),
    },
  }[exposure_severity] || {
    badge: 'bg-slate-800 text-slate-300 border-slate-700',
    border: 'border-slate-800 bg-slate-950/60',
    label: exposure_severity,
    icon: null,
  }

  const urgencyBadge = {
    IMMEDIATE: 'bg-rose-950 text-rose-300 border-rose-800 font-bold animate-pulse',
    URGENT: 'bg-amber-950 text-amber-300 border-amber-800 font-semibold',
    ROUTINE: 'bg-slate-800 text-slate-300 border-slate-700',
    INFORMATION_REQUIRED: 'bg-cyan-950 text-cyan-300 border-cyan-800',
  }[recovery_urgency] || 'bg-slate-800 text-slate-300 border-slate-700'

  return (
    <div className={`p-4 sm:p-5 rounded-xl border ${severityConfigs.border} space-y-3.5`}>
      {/* Header with Severity & Urgency Pills */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2.5 border-b border-slate-800/80 pb-3">
        <div className="flex items-center gap-2.5">
          {severityConfigs.icon}
          <div>
            <span className="text-[10px] uppercase tracking-wider font-semibold text-slate-400 block">
              Exposure Risk Assessment
            </span>
            <span className={`inline-flex items-center px-2 py-0.5 rounded text-xs font-bold border mt-0.5 ${severityConfigs.badge}`}>
              {severityConfigs.label}
            </span>
          </div>
        </div>

        <div className="flex items-center gap-2">
          <span className="text-xs text-slate-400">Recovery Urgency:</span>
          <span className={`px-2.5 py-1 rounded text-xs uppercase tracking-wider border ${urgencyBadge}`}>
            {recovery_urgency}
          </span>
        </div>
      </div>

      {/* Explanation */}
      <p className="text-xs sm:text-sm text-slate-200 leading-relaxed">
        {explanation}
      </p>

      {/* Recommended Immediate Action Box */}
      <div className="p-3 rounded-lg bg-slate-950/90 border border-slate-800 space-y-1">
        <span className="text-[11px] font-bold text-cyan-400 uppercase tracking-wider block">
          Recommended Immediate Action:
        </span>
        <p className="text-xs text-white font-medium leading-relaxed">
          {recommended_immediate_action}
        </p>
      </div>

      {/* Triggered Rule Pills */}
      {triggered_rules.length > 0 && (
        <div className="flex flex-wrap items-center gap-1.5 pt-1">
          <span className="text-[10px] text-slate-500 font-mono">Decision Rules:</span>
          {triggered_rules.map((rule) => (
            <span
              key={rule}
              className="text-[10px] font-mono px-2 py-0.5 rounded bg-slate-900 border border-slate-800 text-slate-400"
            >
              {rule}
            </span>
          ))}
        </div>
      )}
    </div>
  )
}
