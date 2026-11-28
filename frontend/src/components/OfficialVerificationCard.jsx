import React from 'react'
import EvidenceSourceList from './EvidenceSourceList'

/**
 * OfficialVerificationCard - Displays evidence-based government service verification
 * Keeps hostname, service, procedure, and ML risk evaluations independent.
 */
export default function OfficialVerificationCard({ verification }) {
  if (!verification) return null

  const {
    hostname_status = 'unknown_hostname',
    service_status = 'insufficient_evidence',
    procedure_status = 'insufficient_evidence',
    matched_service = null,
    evidence = [],
    conflicting_evidence = [],
    registry_version = '1.0.0',
    limitations,
  } = verification

  const hostStatusConfig = {
    verified_hostname: {
      badge: 'bg-emerald-950 text-emerald-300 border-emerald-800',
      label: 'Verified Official Hostname',
      icon: (
        <svg className="w-4 h-4 text-emerald-400 shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2.2" d="M9 12l2 2 4-4m5.618-4.016A11.955 11.955 0 0112 2.944a11.955 11.955 0 01-8.618 3.04A12.02 12.02 0 003 9c0 5.591 3.824 10.29 9 11.622 5.176-1.332 9-6.03 9-11.622 0-1.042-.133-2.052-.382-3.016z" />
        </svg>
      ),
    },
    stale_evidence: {
      badge: 'bg-amber-950 text-amber-300 border-amber-800',
      label: 'Evidence Audit Due',
      icon: (
        <svg className="w-4 h-4 text-amber-400 shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z" />
        </svg>
      ),
    },
    unknown_hostname: {
      badge: 'bg-slate-800 text-slate-300 border-slate-700',
      label: 'Not in Official Registry',
      icon: (
        <svg className="w-4 h-4 text-slate-400 shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M13 16h-1v-4h-1m1-4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
        </svg>
      ),
    },
    registry_unavailable: {
      badge: 'bg-amber-950 text-amber-300 border-amber-800',
      label: 'Registry Unavailable',
      icon: null,
    },
  }[hostname_status] || {
    badge: 'bg-slate-800 text-slate-300 border-slate-700',
    label: hostname_status,
    icon: null,
  }

  return (
    <div className="bg-slate-950/60 rounded-xl p-4 sm:p-5 border border-slate-800 space-y-4">
      {/* Header with Multi-Dimensional Status Pills */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 border-b border-slate-800/80 pb-3">
        <div>
          <h3 className="text-xs sm:text-sm font-bold text-white flex items-center gap-2">
            <span>Official Government Service Verification</span>
            <span className="text-[10px] text-slate-400 font-mono">Registry v{registry_version}</span>
          </h3>
          <p className="text-[11px] text-slate-400 mt-0.5">
            Cross-checks against authoritative statutory Sri Lankan public records.
          </p>
        </div>

        {/* Hostname Status Badge */}
        <div className={`self-start sm:self-auto inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full text-xs font-semibold border ${hostStatusConfig.badge}`}>
          {hostStatusConfig.icon}
          <span>{hostStatusConfig.label}</span>
        </div>
      </div>

      {/* Claim & Procedure Status Grid (When claims evaluated) */}
      {(service_status !== 'insufficient_evidence' || procedure_status !== 'insufficient_evidence') && (
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-2 text-xs">
          {service_status !== 'insufficient_evidence' && (
            <div className={`p-2.5 rounded-lg border flex items-center justify-between ${
              service_status === 'verified_service'
                ? 'bg-emerald-950/40 border-emerald-800/60 text-emerald-300'
                : 'bg-rose-950/40 border-rose-800/60 text-rose-300'
            }`}>
              <span className="font-medium">Claimed Service:</span>
              <span className="font-bold uppercase tracking-wider text-[11px]">
                {service_status === 'verified_service' ? 'Service Matches' : 'Service Mismatch'}
              </span>
            </div>
          )}

          {procedure_status !== 'insufficient_evidence' && (
            <div className={`p-2.5 rounded-lg border flex items-center justify-between ${
              procedure_status === 'verified_procedure'
                ? 'bg-emerald-950/40 border-emerald-800/60 text-emerald-300'
                : 'bg-rose-950/40 border-rose-800/60 text-rose-300'
            }`}>
              <span className="font-medium">Payment Procedure:</span>
              <span className="font-bold uppercase tracking-wider text-[11px]">
                {procedure_status === 'verified_procedure' ? 'Procedure Verified' : 'Procedure Conflict'}
              </span>
            </div>
          )}
        </div>
      )}

      {/* Conflicting Evidence Warnings */}
      {conflicting_evidence && conflicting_evidence.length > 0 && (
        <div className="p-3 bg-rose-950/40 border border-rose-900/80 rounded-lg text-rose-200 text-xs space-y-1">
          <strong className="text-rose-100 flex items-center gap-1.5">
            <svg className="w-4 h-4 text-rose-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z" />
            </svg>
            <span>Documented Procedural Mismatches:</span>
          </strong>
          <ul className="list-disc list-inside space-y-1 pl-1 text-[11px] leading-relaxed">
            {conflicting_evidence.map((conflict, idx) => (
              <li key={idx}>{conflict}</li>
            ))}
          </ul>
        </div>
      )}

      {/* Matched Service Details (If official record matches) */}
      {matched_service ? (
        <div className="bg-slate-900/60 rounded-lg p-3.5 border border-slate-800 space-y-2.5 text-xs">
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-1 border-b border-slate-800/80 pb-2">
            <div>
              <span className="font-bold text-white text-sm">{matched_service.service_name}</span>
              <span className="block text-[11px] text-cyan-400 font-medium">{matched_service.organisation}</span>
            </div>
            <span className="self-start sm:self-auto text-[10px] uppercase font-mono px-2 py-0.5 rounded bg-slate-800 text-slate-300">
              {matched_service.category}
            </span>
          </div>

          <div className="space-y-1">
            <span className="text-[11px] font-semibold text-slate-300 uppercase tracking-wider block">Official Procedure:</span>
            <p className="text-slate-300 leading-relaxed text-[11px]">{matched_service.official_procedure}</p>
          </div>

          {/* Official Contact Channels */}
          {matched_service.official_contact_channels && (
            <div className="pt-2 border-t border-slate-800/80 grid grid-cols-2 sm:grid-cols-3 gap-2 text-[11px]">
              <div>
                <span className="text-slate-400 block">Citizen Hotline:</span>
                <span className="font-mono text-cyan-400 font-bold">
                  {matched_service.official_contact_channels.national_citizen_hotline || '1919'}
                </span>
              </div>
              {matched_service.official_contact_channels.emergency && (
                <div>
                  <span className="text-slate-400 block">Police Emergency:</span>
                  <span className="font-mono text-rose-400 font-bold">
                    {matched_service.official_contact_channels.emergency}
                  </span>
                </div>
              )}
              {matched_service.official_contact_channels.general_inquiries && (
                <div>
                  <span className="text-slate-400 block">General Inquiries:</span>
                  <span className="font-mono text-slate-300">
                    {matched_service.official_contact_channels.general_inquiries}
                  </span>
                </div>
              )}
            </div>
          )}

          {limitations && (
            <div className="text-[10px] text-amber-300/80 bg-amber-950/20 p-2 rounded border border-amber-900/40">
              <strong>Limitations:</strong> {limitations}
            </div>
          )}
        </div>
      ) : (
        <div className="p-3 rounded-lg bg-slate-900/40 border border-slate-800/60 text-xs text-slate-400 flex items-start gap-2">
          <svg className="w-4 h-4 text-slate-400 shrink-0 mt-0.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M13 16h-1v-4h-1m1-4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
          </svg>
          <div className="leading-relaxed text-[11px]">
            This hostname was not found in our current official service registry. Unknown hostnames are not automatically classified as phishing, but citizens should exercise caution and verify unexpected requests via <strong>1919</strong>.
          </div>
        </div>
      )}

      {/* Primary Evidence Citations */}
      <EvidenceSourceList evidence={evidence} />
    </div>
  )
}
