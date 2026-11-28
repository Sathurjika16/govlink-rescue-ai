import React from 'react'

export default function RecoverySummary({ session, onReset }) {
  if (!session) return null

  const {
    recovery_tasks = [],
    completed_task_ids = [],
    replan_count = 0,
    plan_version = 1,
  } = session

  const completedCount = completed_task_ids.length
  const totalCount = recovery_tasks.length
  const unresolvedTasks = recovery_tasks.filter((t) => t.status !== 'COMPLETED')

  return (
    <div className="p-5 sm:p-6 rounded-2xl bg-slate-900/90 border border-slate-800 space-y-5">
      {/* Header */}
      <div className="flex items-center gap-3 border-b border-slate-800 pb-4">
        <div className="w-10 h-10 rounded-xl bg-cyan-950 border border-cyan-800 flex items-center justify-center text-cyan-400 shrink-0">
          <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2.2" d="M9 12l2 2 4-4m5.618-4.016A11.955 11.955 0 0112 2.944a11.955 11.955 0 01-8.618 3.04A12.02 12.02 0 003 9c0 5.591 3.824 10.29 9 11.622 5.176-1.332 9-6.03 9-11.622 0-1.042-.133-2.052-.382-3.016z" />
          </svg>
        </div>

        <div>
          <h3 className="text-base sm:text-lg font-bold text-white">
            Recommended Containment Tasks Actioned
          </h3>
          <p className="text-xs text-slate-400 mt-0.5">
            {completedCount} of {totalCount} recommended actions completed (Plan v{plan_version}, {replan_count} replanning cycles).
          </p>
        </div>
      </div>

      {/* Unresolved / Attention Required Tasks (if any remain incomplete or blocked) */}
      {unresolvedTasks.length > 0 && (
        <div className="p-4 rounded-xl bg-amber-950/30 border border-amber-900/60 space-y-2 text-xs">
          <h4 className="font-bold text-amber-300 uppercase tracking-wider text-[11px] flex items-center gap-1.5">
            <svg className="w-4 h-4 text-amber-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z" />
            </svg>
            <span>Unresolved or Blocked Tasks Remaining:</span>
          </h4>
          <p className="text-slate-300">
            The following actions were not marked completed and require continued attention:
          </p>
          <ul className="space-y-1.5 text-slate-300 pt-1">
            {unresolvedTasks.map((t) => (
              <li key={t.task_id} className="flex items-start justify-between gap-2 p-2 rounded bg-slate-950 border border-slate-800">
                <span className="font-medium text-slate-200">{t.task_title}</span>
                <span className="text-[10px] px-2 py-0.5 rounded font-mono uppercase bg-slate-800 text-amber-300 border border-slate-700 shrink-0">
                  {t.status} ({t.urgency})
                </span>
              </li>
            ))}
          </ul>
        </div>
      )}

      {/* Ongoing Vigilance & Long-Term Precaution Box */}
      <div className="p-4 rounded-xl bg-slate-950 border border-slate-800 space-y-2.5 text-xs">
        <h4 className="font-bold text-cyan-400 uppercase tracking-wider text-[11px]">
          Ongoing Monitoring & Follow-Up Guidance:
        </h4>

        <ul className="space-y-2 text-slate-300">
          <li className="flex items-start gap-2">
            <span className="text-cyan-400 font-bold">•</span>
            <span>
              <strong>Review monthly bank statements:</strong> Monitor accounts closely for the next 30 to 60 days for unusual micro-charges.
            </span>
          </li>
          <li className="flex items-start gap-2">
            <span className="text-cyan-400 font-bold">•</span>
            <span>
              <strong>Preserve complaint receipts:</strong> Retain copies of your bank dispute reference numbers, CERT incident tickets, and certified police CIB receipts.
            </span>
          </li>
          <li className="flex items-start gap-2">
            <span className="text-cyan-400 font-bold">•</span>
            <span>
              <strong>Watch for unexpected phone disconnects:</strong> If your mobile SIM suddenly shows 'No Service', contact your operator immediately to rule out unauthorized SIM swaps.
            </span>
          </li>
          <li className="flex items-start gap-2">
            <span className="text-cyan-400 font-bold">•</span>
            <span>
              <strong>Official Service Inquiries:</strong> Always verify municipal fees or traffic fines through GIC 1919 or at a Post Office.
            </span>
          </li>
        </ul>
      </div>

      {/* Safety & Legal Boundary Notice */}
      <p className="text-[11px] text-slate-400 leading-relaxed border-t border-slate-800/80 pt-3">
        * <strong>Important Safe Harbor:</strong> GovLink Rescue AI is an automated advisory support system. Task completion means you have carried out recommended containment and reporting steps; it does NOT guarantee that the citizen is safe, that compromised credentials will not be abused, or that transferred funds will be recovered. Formal fraud investigations and reversals are solely determined by your financial institution and law enforcement authorities.
      </p>

      {/* Action Buttons */}
      <div className="flex justify-end pt-2">
        <button
          type="button"
          onClick={onReset}
          className="inline-flex items-center gap-2 px-5 py-2.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-xs sm:text-sm font-semibold text-white transition cursor-pointer min-h-[44px]"
        >
          <svg className="w-4 h-4 text-cyan-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2.2" d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15" />
          </svg>
          <span>Start New Incident Assessment</span>
        </button>
      </div>
    </div>
  )
}
