import React, { useState } from 'react'

const FEEDBACK_OPTIONS = [
  { value: 'call_center_queue_long', label: 'Hotline engaged / Queue congested / No operator available' },
  { value: 'number_unreachable', label: 'Hotline number unreachable / Call failed' },
  { value: 'no_mobile_banking_app', label: 'Do not have mobile banking app installed on trusted device' },
  { value: 'app_error_or_failed', label: 'Mobile app shows error / Connection failed' },
  { value: 'branch_closed_or_inaccessible', label: 'Bank branch is closed or inaccessible' },
  { value: 'do_not_have_details_on_hand', label: 'Do not have required card or account details on hand' },
  { value: 'other_obstacle', label: 'Other operational obstacle' },
]

export default function TaskFeedbackDialog({ task, currentPlanVersion, onSubmit, onClose, loading }) {
  if (!task) return null

  const [reason, setReason] = useState(FEEDBACK_OPTIONS[0].value)
  const [hasLoss, setHasLoss] = useState(false)
  const [newOtp, setNewOtp] = useState(false)

  const handleSubmit = (e) => {
    e.preventDefault()

    const newExposures = []
    if (newOtp) {
      newExposures.push('shared_otp_code')
    }

    onSubmit({
      task_id: task.task_id,
      status: 'BLOCKED',
      feedback_reason: reason,
      expected_plan_version: currentPlanVersion || undefined,
      new_exposures: newExposures.length > 0 ? newExposures : null,
      new_financial_loss_reported: hasLoss ? true : null,
    })
  }

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/70 backdrop-blur-sm">
      <div className="w-full max-w-lg rounded-2xl bg-slate-900 border border-slate-700 shadow-2xl p-5 sm:p-6 space-y-4">
        {/* Header */}
        <div className="flex items-center justify-between border-b border-slate-800 pb-3">
          <div>
            <h3 className="text-sm sm:text-base font-bold text-white flex items-center gap-2">
              <span className="w-2.5 h-2.5 rounded-full bg-rose-500 animate-ping" />
              <span>Report Blocked Task / Dynamic Replan</span>
            </h3>
            <p className="text-xs text-slate-400 mt-0.5">
              Task: <strong className="text-slate-200">{task.task_title}</strong>
            </p>
          </div>

          <button
            onClick={onClose}
            className="text-slate-400 hover:text-white p-1 rounded-lg hover:bg-slate-800 transition"
          >
            <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M6 18L18 6M6 6l12 12" />
            </svg>
          </button>
        </div>

        <form onSubmit={handleSubmit} className="space-y-4">
          {/* Structured Obstacle Selection */}
          <div className="space-y-2">
            <label className="text-xs font-semibold text-slate-200 block">
              What obstacle prevented you from completing this action?
            </label>

            <div className="space-y-1.5 text-xs">
              {FEEDBACK_OPTIONS.map((opt) => (
                <label
                  key={opt.value}
                  className="flex items-center gap-2.5 p-2.5 rounded-lg bg-slate-950/60 border border-slate-800 cursor-pointer text-slate-300 hover:border-slate-700"
                >
                  <input
                    type="radio"
                    name="blocked_reason"
                    value={opt.value}
                    checked={reason === opt.value}
                    onChange={(e) => setReason(e.target.value)}
                    className="text-rose-600 focus:ring-rose-500 bg-slate-900 border-slate-700 shrink-0"
                  />
                  <span>{opt.label}</span>
                </label>
              ))}
            </div>
          </div>

          {/* Privacy Note: No Free-Text */}
          <div className="p-2.5 rounded-lg bg-slate-950/40 border border-slate-800/60 text-[11px] text-slate-400">
            <span>Feedback is recorded through structured selections to prevent inadvertent disclosure of account numbers or passwords.</span>
          </div>

          {/* Situation Updates / Replan Triggers */}
          <div className="p-3.5 rounded-xl bg-rose-950/30 border border-rose-900/60 space-y-2.5">
            <span className="text-[11px] font-bold text-rose-300 uppercase tracking-wider block">
              Has New Financial Loss or Exposure Occurred?
            </span>

            <label className="flex items-start gap-2.5 text-xs text-rose-200 cursor-pointer">
              <input
                type="checkbox"
                checked={hasLoss}
                onChange={(e) => setHasLoss(e.target.checked)}
                className="w-4 h-4 rounded text-rose-600 bg-slate-900 border-rose-800 mt-0.5 shrink-0"
              />
              <span>
                <strong>Money was deducted</strong> / An unauthorized charge just appeared on my account
              </span>
            </label>

            <label className="flex items-start gap-2.5 text-xs text-rose-200 cursor-pointer">
              <input
                type="checkbox"
                checked={newOtp}
                onChange={(e) => setNewOtp(e.target.checked)}
                className="w-4 h-4 rounded text-rose-600 bg-slate-900 border-rose-800 mt-0.5 shrink-0"
              />
              <span>
                <strong>I also shared an SMS OTP or PIN</strong> that I did not mention earlier
              </span>
            </label>
          </div>

          {/* Action Buttons */}
          <div className="flex items-center justify-end gap-2.5 pt-2">
            <button
              type="button"
              onClick={onClose}
              className="px-4 py-2 rounded-lg bg-slate-800 hover:bg-slate-700 text-xs text-slate-300 font-semibold cursor-pointer"
            >
              Cancel
            </button>
            <button
              type="submit"
              disabled={loading}
              className="px-4 py-2 rounded-lg bg-rose-600 hover:bg-rose-500 active:bg-rose-700 text-xs font-bold text-white transition shadow-md cursor-pointer disabled:opacity-50"
            >
              {loading ? 'Re-evaluating Plan...' : 'Submit Obstacle & Replan'}
            </button>
          </div>
        </form>
      </div>
    </div>
  )
}
