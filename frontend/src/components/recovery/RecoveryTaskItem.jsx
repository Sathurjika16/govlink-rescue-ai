import React, { useState } from 'react'

export default function RecoveryTaskItem({ task, onUpdateStatus, onReportBlocked }) {
  const {
    task_id,
    task_title,
    task_description,
    category,
    priority,
    urgency,
    reason,
    status,
    official_contact_reference,
    evidence_ids = [],
  } = task

  const isDone = status === 'COMPLETED'
  const isBlocked = status === 'BLOCKED'

  const statusConfig = {
    PENDING: { badge: 'bg-slate-800 text-slate-300 border-slate-700', label: 'Action Required' },
    IN_PROGRESS: { badge: 'bg-cyan-950 text-cyan-300 border-cyan-800', label: 'In Progress' },
    COMPLETED: { badge: 'bg-emerald-950 text-emerald-300 border-emerald-800', label: 'Completed' },
    BLOCKED: { badge: 'bg-rose-950 text-rose-300 border-rose-800', label: 'Blocked / Unreachable' },
    FAILED: { badge: 'bg-amber-950 text-amber-300 border-amber-800', label: 'Unsuccessful' },
    NOT_APPLICABLE: { badge: 'bg-slate-900 text-slate-500 border-slate-800', label: 'Not Applicable' },
    SUPERSEDED: { badge: 'bg-slate-900 text-slate-500 border-slate-800', label: 'Superseded' },
  }[status] || { badge: 'bg-slate-800 text-slate-300 border-slate-700', label: status }

  const urgencyPill = {
    IMMEDIATE: 'bg-rose-950/80 text-rose-300 border-rose-800 font-bold',
    URGENT: 'bg-amber-950/80 text-amber-300 border-amber-800 font-semibold',
    ROUTINE: 'bg-slate-800 text-slate-300 border-slate-700',
    INFORMATION_REQUIRED: 'bg-cyan-950 text-cyan-300 border-cyan-800',
  }[urgency] || 'bg-slate-800 text-slate-300 border-slate-700'

  return (
    <div className={`p-4 sm:p-5 rounded-xl border transition space-y-3 ${
      isDone
        ? 'bg-emerald-950/20 border-emerald-800/60 opacity-90'
        : isBlocked
        ? 'bg-rose-950/20 border-rose-800/80'
        : 'bg-slate-950/70 border-slate-800 hover:border-slate-700'
    }`}>
      {/* Top Bar: Priority, Category, Urgency, Status */}
      <div className="flex flex-wrap items-center justify-between gap-2 border-b border-slate-800/60 pb-2.5">
        <div className="flex items-center gap-2">
          <span className="w-6 h-6 rounded-full bg-slate-900 border border-slate-700 flex items-center justify-center text-xs font-bold font-mono text-cyan-400 shrink-0">
            {priority}
          </span>
          <span className="text-[11px] font-mono uppercase tracking-wider text-slate-400">
            {category.replace('_', ' ')}
          </span>
          <span className={`text-[10px] px-2 py-0.5 rounded border ${urgencyPill}`}>
            {urgency}
          </span>
        </div>

        <span className={`text-[11px] px-2.5 py-0.5 rounded-full border font-semibold ${statusConfig.badge}`}>
          {statusConfig.label}
        </span>
      </div>

      {/* Title & Description */}
      <div>
        <h4 className={`text-sm sm:text-base font-bold ${isDone ? 'line-through text-slate-400' : 'text-white'}`}>
          {task_title}
        </h4>
        <p className="text-xs sm:text-sm text-slate-300 mt-1.5 leading-relaxed">
          {task_description}
        </p>
      </div>

      {/* Reason Box */}
      <div className="p-2.5 rounded-lg bg-slate-900/80 border border-slate-800/80 text-xs text-slate-300 flex items-start gap-2">
        <span className="font-semibold text-cyan-400 shrink-0">Reason:</span>
        <span className="text-slate-300">{reason}</span>
      </div>

      {/* Official Contact Reference if present */}
      {official_contact_reference && (
        <div className="p-3 rounded-lg bg-cyan-950/30 border border-cyan-800/60 text-xs text-cyan-200 flex flex-col sm:flex-row sm:items-center justify-between gap-2">
          <div>
            <strong className="text-cyan-100 block">
              {official_contact_reference.entity || official_contact_reference.authority || 'Verified Authority Contact:'}
            </strong>
            {official_contact_reference.note && (
              <span className="text-[11px] text-cyan-300 block">{official_contact_reference.note}</span>
            )}
          </div>

          <div className="flex items-center gap-2 shrink-0">
            {official_contact_reference.hotline && (
              <a
                href={`tel:${official_contact_reference.hotline.replace(/\s+/g, '')}`}
                className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-cyan-800 hover:bg-cyan-700 text-white font-bold text-xs transition"
              >
                <svg className="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M3 5a2 2 0 012-2h3.28a1 1 0 01.948.684l1.498 4.493a1 1 0 01-.502 1.21l-2.257 1.13a11.042 11.042 0 005.516 5.516l1.13-2.257a1 1 0 011.21-.502l4.493 1.498a1 1 0 01.684.949V19a2 2 0 01-2 2h-1C9.716 21 3 14.284 3 6V5z" />
                </svg>
                <span>Call {official_contact_reference.hotline}</span>
              </a>
            )}
            {official_contact_reference.phone && (
              <a
                href={`tel:${official_contact_reference.phone.replace(/\s+/g, '')}`}
                className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-cyan-800 hover:bg-cyan-700 text-white font-bold text-xs transition"
              >
                <span>Call {official_contact_reference.phone}</span>
              </a>
            )}
            {official_contact_reference.email && (
              <a
                href={`mailto:${official_contact_reference.email}`}
                className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-cyan-300 text-xs border border-slate-700"
              >
                <span>Email {official_contact_reference.email}</span>
              </a>
            )}
          </div>
        </div>
      )}

      {/* Action Confirmation Buttons */}
      <div className="pt-2 flex flex-wrap items-center justify-between gap-2 border-t border-slate-800/60">
        <div className="flex items-center gap-1.5 text-[11px] text-slate-500 font-mono">
          {evidence_ids.length > 0 && (
            <span>Evidence: {evidence_ids.join(', ')}</span>
          )}
        </div>

        <div className="flex items-center gap-2">
          {!isDone ? (
            <>
              <button
                type="button"
                onClick={() => onReportBlocked(task)}
                className="px-3 py-1.5 rounded-lg bg-slate-900 hover:bg-slate-800 active:bg-slate-700 text-xs text-rose-300 border border-slate-800 hover:border-rose-800 transition cursor-pointer"
              >
                Report Blocked / Unreachable
              </button>
              <button
                type="button"
                onClick={() => onUpdateStatus(task_id, 'COMPLETED')}
                className="inline-flex items-center gap-1.5 px-3.5 py-1.5 rounded-lg bg-emerald-600 hover:bg-emerald-500 active:bg-emerald-700 text-xs font-bold text-white transition shadow-sm cursor-pointer"
              >
                <svg className="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2.5" d="M5 13l4 4L19 7" />
                </svg>
                <span>Mark as Completed</span>
              </button>
            </>
          ) : (
            <div className="inline-flex items-center gap-1.5 text-xs font-semibold text-emerald-400">
              <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
              </svg>
              <span>Confirmed Done by You</span>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
