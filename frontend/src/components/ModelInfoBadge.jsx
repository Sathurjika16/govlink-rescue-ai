import React from 'react'

/**
 * ModelInfoBadge - Displays transparency metadata and official verification boundary
 */
export default function ModelInfoBadge({
  modelName = 'GovLink Rescue AI - Phishing URL Detector',
  modelVersion = '1.0.0',
  verificationStatus = 'not_checked',
  disclaimer = '',
}) {
  return (
    <div className="bg-slate-950/40 border border-slate-800/80 rounded-xl p-3.5 sm:p-4 text-xs text-slate-400 space-y-2.5">
      <div className="flex flex-wrap items-center justify-between gap-2 border-b border-slate-800/80 pb-2">
        <div className="flex items-center gap-2">
          <span className="text-[11px] font-semibold text-slate-300 uppercase tracking-wider">Inference Model</span>
          <span className="font-mono text-cyan-400 bg-cyan-950/50 px-2 py-0.5 rounded border border-cyan-800 text-[11px]">
            {modelName} (v{modelVersion})
          </span>
        </div>

        {/* Phase 2C Official Verification Boundary Status */}
        <div className="flex items-center gap-1.5 text-[11px]">
          <span className="text-slate-400">Official Service Registry:</span>
          <span className="px-2 py-0.5 rounded-full bg-slate-900 border border-slate-700 text-slate-300 font-mono">
            {verificationStatus === 'not_checked' ? 'Not Checked (Phase 3)' : verificationStatus}
          </span>
        </div>
      </div>

      <p className="text-[11px] leading-relaxed text-slate-400">
        {disclaimer || 'This is an ML-based risk estimate, not a guarantee of website safety.'}
      </p>

      <div className="text-[10px] text-slate-400 leading-normal pt-0.5">
        <strong>Transparency Note:</strong> Machine learning pattern estimation and official government service whitelist verification are separate processes. High risk on an official domain or low risk on an unfamiliar domain requires multi-factor evaluation.
      </div>
    </div>
  )
}
