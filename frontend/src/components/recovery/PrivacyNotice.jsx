import React from 'react'

/**
 * PrivacyNotice - Reassures citizens that actual credentials/OTPs are never requested
 */
export default function PrivacyNotice() {
  return (
    <div className="p-3 sm:p-4 rounded-xl bg-slate-900/80 border border-slate-800 flex items-start gap-3 text-xs text-slate-300">
      <div className="p-2 rounded-lg bg-cyan-950/80 border border-cyan-800 text-cyan-400 shrink-0 mt-0.5">
        <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M12 15v2m-6 4h12a2 2 0 002-2v-6a2 2 0 00-2-2H6a2 2 0 00-2 2v6a2 2 0 002 2zm10-10V7a4 4 0 00-8 0v4h8z" />
        </svg>
      </div>
      <div className="space-y-1">
        <h4 className="font-bold text-white text-xs sm:text-sm">
          Privacy-by-Design & Security Assurance
        </h4>
        <p className="leading-relaxed text-slate-300">
          GovLink Rescue AI assesses <strong className="text-white">exposure categories only</strong>. We will <span className="text-rose-300 font-semibold underline decoration-rose-500">never ask you</span> to enter actual passwords, OTP codes, PINs, full bank card numbers, or NIC numbers. Recovery plans run strictly in local memory and are never shared with advertisers or third parties.
        </p>
      </div>
    </div>
  )
}
