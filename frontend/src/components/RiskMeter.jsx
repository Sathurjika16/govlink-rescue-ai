import React from 'react'

/**
 * RiskMeter - Visual and accessible risk score gauge
 * Displays estimated phishing probability percentage with colored zone indicators.
 */
export default function RiskMeter({ probability = 0.0, riskLevel = 'low' }) {
  const percentage = Math.min(100, Math.max(0, probability * 100))

  // Determine theme styles based on riskLevel
  const config = {
    low: {
      color: 'text-emerald-400',
      bgColor: 'bg-emerald-500',
      borderColor: 'border-emerald-500/30',
      badgeBg: 'bg-emerald-950/80 text-emerald-300 border-emerald-800',
      title: 'Low Risk',
      description: 'The URL exhibits low structural phishing indicators.',
      icon: (
        <svg className="w-5 h-5 text-emerald-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M9 12l2 2 4-4m5.618-4.016A11.955 11.955 0 0112 2.944a11.955 11.955 0 01-8.618 3.04A12.02 12.02 0 003 9c0 5.591 3.824 10.29 9 11.622 5.176-1.332 9-6.03 9-11.622 0-1.042-.133-2.052-.382-3.016z" />
        </svg>
      ),
    },
    suspicious: {
      color: 'text-amber-400',
      bgColor: 'bg-amber-500',
      borderColor: 'border-amber-500/30',
      badgeBg: 'bg-amber-950/80 text-amber-300 border-amber-800',
      title: 'Suspicious',
      description: 'Ambiguous or moderate risk patterns detected. Proceed with caution.',
      icon: (
        <svg className="w-5 h-5 text-amber-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z" />
        </svg>
      ),
    },
    high: {
      color: 'text-rose-400',
      bgColor: 'bg-rose-500',
      borderColor: 'border-rose-500/30',
      badgeBg: 'bg-rose-950/80 text-rose-300 border-rose-800',
      title: 'High Risk',
      description: 'High-confidence impersonation or phishing patterns detected.',
      icon: (
        <svg className="w-5 h-5 text-rose-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M12 8v4m0 4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
        </svg>
      ),
    },
  }[riskLevel] || {
    color: 'text-slate-400',
    bgColor: 'bg-slate-500',
    borderColor: 'border-slate-800',
    badgeBg: 'bg-slate-900 text-slate-300 border-slate-700',
    title: 'Unknown',
    description: 'Score unavailable.',
    icon: null,
  }

  return (
    <div className="bg-slate-950/60 rounded-xl p-4 sm:p-5 border border-slate-800 space-y-4">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
        <div className="flex items-center gap-2.5">
          <div className="p-2 rounded-lg bg-slate-900 border border-slate-800 shrink-0">
            {config.icon}
          </div>
          <div>
            <div className="flex items-center gap-2">
              <span className="text-xs uppercase tracking-wider font-semibold text-slate-400">Risk Assessment</span>
              <span className={`px-2 py-0.5 text-xs font-bold rounded-full border ${config.badgeBg}`}>
                {config.title}
              </span>
            </div>
            <p className="text-xs text-slate-400 mt-0.5">{config.description}</p>
          </div>
        </div>

        <div className="text-left sm:text-right shrink-0">
          <span className="text-2xl sm:text-3xl font-black font-mono tracking-tight text-white">
            {percentage.toFixed(1)}%
          </span>
          <span className="block text-[11px] text-slate-400 font-medium">Estimated Risk Score</span>
        </div>
      </div>

      {/* Progress Track */}
      <div className="space-y-1.5">
        <div className="h-3 w-full bg-slate-900 rounded-full overflow-hidden p-0.5 border border-slate-800 flex relative">
          {/* Multi-tier gradient track background */}
          <div className="absolute inset-0 bg-gradient-to-r from-emerald-500/20 via-amber-500/20 to-rose-500/20"></div>
          
          {/* Active Progress Fill */}
          <div
            className={`h-full rounded-full transition-all duration-700 ease-out ${config.bgColor}`}
            style={{ width: `${Math.max(percentage, 3)}%` }}
            role="progressbar"
            aria-valuenow={percentage}
            aria-valuemin="0"
            aria-valuemax="100"
            aria-label="Phishing probability gauge"
          />
        </div>

        {/* Legend Scale */}
        <div className="flex justify-between items-center text-[10px] text-slate-400 px-1 font-mono">
          <span className="flex items-center gap-1">
            <span className="w-1.5 h-1.5 rounded-full bg-emerald-500"></span> Low (&lt;25%)
          </span>
          <span className="flex items-center gap-1">
            <span className="w-1.5 h-1.5 rounded-full bg-amber-500"></span> Suspicious (25-69%)
          </span>
          <span className="flex items-center gap-1">
            <span className="w-1.5 h-1.5 rounded-full bg-rose-500"></span> High (&#8805;70%)
          </span>
        </div>
      </div>
    </div>
  )
}
