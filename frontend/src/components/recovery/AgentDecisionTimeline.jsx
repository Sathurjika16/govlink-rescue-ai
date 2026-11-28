import React, { useState } from 'react'

export default function AgentDecisionTimeline({ decisionHistory = [], stateVersion = 1, currentAgentState = '' }) {
  const [isOpen, setIsOpen] = useState(false)

  if (!decisionHistory || decisionHistory.length === 0) return null

  return (
    <div className="rounded-xl border border-slate-800 bg-slate-950/70 overflow-hidden">
      {/* Accordion Toggle Header */}
      <button
        type="button"
        onClick={() => setIsOpen(!isOpen)}
        className="w-full px-4 py-3 flex items-center justify-between text-left hover:bg-slate-900/50 transition cursor-pointer"
      >
        <div className="flex items-center gap-2">
          <span className="w-2 h-2 rounded-full bg-cyan-400 animate-pulse" />
          <span className="text-xs font-bold text-white uppercase tracking-wider">
            Agent Decision Trace & State History
          </span>
          <span className="text-[10px] font-mono px-2 py-0.5 rounded bg-slate-800 text-slate-300">
            {decisionHistory.length} events (State v{stateVersion})
          </span>
        </div>

        <div className="flex items-center gap-2 text-xs text-slate-400">
          <span className="font-mono text-[11px] text-cyan-400">State: {currentAgentState}</span>
          <svg
            className={`w-4 h-4 transform transition-transform ${isOpen ? 'rotate-180' : ''}`}
            fill="none"
            stroke="currentColor"
            viewBox="0 0 24 24"
          >
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M19 9l-7 7-7-7" />
          </svg>
        </div>
      </button>

      {/* Expanded Timeline View */}
      {isOpen && (
        <div className="px-4 pb-4 pt-2 border-t border-slate-800/80 space-y-3">
          <p className="text-[11px] text-slate-400">
            Audit log of autonomous decision cycles executed by the recovery agent. Transparent and reproducible for competition evaluation.
          </p>

          <div className="space-y-2.5 max-h-72 overflow-y-auto pr-1">
            {decisionHistory.map((d, index) => (
              <div
                key={d.decision_id || index}
                className="p-3 rounded-lg bg-slate-900/90 border border-slate-800 space-y-1.5 text-xs"
              >
                <div className="flex flex-wrap items-center justify-between gap-1 border-b border-slate-800/60 pb-1">
                  <div className="flex items-center gap-2 font-mono">
                    <span className="text-cyan-400 font-bold">{d.decision_id}</span>
                    <span className="text-slate-500">|</span>
                    <span className="text-slate-300 font-semibold">{d.previous_state} → {d.new_state}</span>
                  </div>

                  <span className="text-[10px] font-mono text-slate-500">
                    {new Date(d.timestamp).toLocaleTimeString()}
                  </span>
                </div>

                <p className="text-slate-200 text-xs leading-relaxed">
                  {d.decision_summary}
                </p>

                <div className="flex flex-wrap items-center gap-2 text-[10px] font-mono text-slate-400 pt-0.5">
                  <span className="text-cyan-400">Tool: {d.tool_selected}</span>
                  <span>•</span>
                  <span className="text-amber-400">Rule: {d.rule_id}</span>
                  <span>•</span>
                  <span>Plan v{d.plan_version}</span>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}
