import React from 'react'

export default function ReplanNotification({ planVersion, replanCount, replanReason }) {
  if (!replanCount || replanCount === 0) return null

  return (
    <div className="p-3.5 sm:p-4 rounded-xl bg-amber-950/40 border border-amber-800/80 flex items-start gap-3 text-xs text-amber-200">
      <div className="p-2 rounded-lg bg-amber-900/60 border border-amber-700 text-amber-300 shrink-0 mt-0.5 animate-pulse">
        <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2.2" d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15" />
        </svg>
      </div>

      <div className="space-y-1 flex-1">
        <div className="flex flex-wrap items-center justify-between gap-1.5">
          <strong className="text-amber-100 font-bold text-xs sm:text-sm flex items-center gap-1.5">
            <span>Dynamic Replanning Triggered</span>
            <span className="text-[10px] font-mono px-2 py-0.5 rounded bg-amber-900 border border-amber-700 text-amber-200">
              Plan v{planVersion}
            </span>
          </strong>
          <span className="text-[11px] text-amber-400 font-mono">
            {replanCount} {replanCount === 1 ? 'replan' : 'replans'} executed
          </span>
        </div>

        <p className="leading-relaxed text-amber-200/90 text-xs">
          {replanReason || 'The agent adjusted your recovery tasks to address blocked actions or newly reported exposure.'}
        </p>
      </div>
    </div>
  )
}
