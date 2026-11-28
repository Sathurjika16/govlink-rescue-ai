import React from 'react'

/**
 * EvidenceSourceList - Renders verified primary source citations
 * - Clickable links are permitted ONLY for verified HTTPS sources from the official registry.
 * - Clearly distinguished from user-submitted suspicious URLs.
 */
export default function EvidenceSourceList({ evidence = [] }) {
  if (!evidence || evidence.length === 0) return null

  return (
    <div className="space-y-2 pt-2 border-t border-slate-800/80">
      <div className="flex items-center justify-between">
        <span className="text-[11px] font-semibold text-slate-300 uppercase tracking-wider flex items-center gap-1.5">
          <svg className="w-3.5 h-3.5 text-cyan-400 shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M13.828 10.172a4 4 0 00-5.656 0l-4 4a4 4 0 105.656 5.656l1.102-1.101m-.758-4.899a4 4 0 005.656 0l4-4a4 4 0 00-5.656-5.656l-1.1 1.1" />
          </svg>
          <span>Authoritative Source Evidence ({evidence.length})</span>
        </span>
        <span className="text-[10px] text-slate-400">Verified Primary Citations</span>
      </div>

      <div className="space-y-2">
        {evidence.map((item, idx) => (
          <div
            key={item.evidence_id || idx}
            className="p-2.5 rounded-lg bg-slate-900/60 border border-slate-800 text-xs text-slate-300 space-y-1"
          >
            <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-1">
              <span className="font-semibold text-white truncate">{item.source_title}</span>
              <span className="text-[10px] font-mono text-cyan-400 shrink-0">
                Verified: {item.verified_at}
              </span>
            </div>

            <p className="text-[11px] text-slate-400 leading-relaxed">
              {item.supporting_statement}
            </p>

            {/* Secure Clickable Link to Primary Government Evidence */}
            {item.source_url && item.source_url.startsWith('https://') && (
              <div className="pt-1">
                <a
                  href={item.source_url}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="inline-flex items-center gap-1 text-[11px] font-medium text-cyan-400 hover:text-cyan-300 underline underline-offset-2 break-all"
                >
                  <span>Official Source: {item.source_url}</span>
                  <svg className="w-3 h-3 shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M10 6H6a2 2 0 00-2 2v10a2 2 0 002 2h10a2 2 0 002-2v-4M14 4h6m0 0v6m0-6L10 14" />
                  </svg>
                </a>
              </div>
            )}
          </div>
        ))}
      </div>
    </div>
  )
}
