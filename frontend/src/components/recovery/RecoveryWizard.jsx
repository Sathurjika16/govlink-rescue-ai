import React, { useState } from 'react'
import PrivacyNotice from './PrivacyNotice'
import IncidentIntakeForm from './IncidentIntakeForm'
import ExposureQuestionnaire from './ExposureQuestionnaire'
import ExposureRiskCard from './ExposureRiskCard'
import RecoveryTaskItem from './RecoveryTaskItem'
import TaskFeedbackDialog from './TaskFeedbackDialog'
import ReplanNotification from './ReplanNotification'
import AgentDecisionTimeline from './AgentDecisionTimeline'
import RecoverySummary from './RecoverySummary'
import {
  createRecoverySession,
  submitExposureAssessment,
  submitTaskFeedback,
  deleteRecoverySession,
} from '../../services/api'

export default function RecoveryWizard({ initialUrl = '', initialService = '', onClose }) {
  const [step, setStep] = useState('intake') // 'intake' | 'questionnaire' | 'plan' | 'summary'
  const [session, setSession] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)
  const [blockedTask, setBlockedTask] = useState(null)

  // Step 1: Initialize Session
  const handleIntakeSubmit = async (intakeData) => {
    setLoading(true)
    setError(null)
    try {
      const data = await createRecoverySession(intakeData)
      setSession(data)
      setStep('questionnaire')
    } catch (err) {
      setError(err.message || 'Failed to start recovery session.')
    } finally {
      setLoading(false)
    }
  }

  // Step 2: Submit Exposure Assessment
  const handleExposureSubmit = async (exposureData) => {
    if (!session?.session_id) return
    setLoading(true)
    setError(null)
    try {
      const data = await submitExposureAssessment(session.session_id, exposureData)
      setSession(data)
      setStep('plan')
    } catch (err) {
      setError(err.message || 'Failed to generate recovery plan.')
    } finally {
      setLoading(false)
    }
  }

  // Step 3: Complete Task
  const handleUpdateTaskStatus = async (taskId, newStatus) => {
    if (!session?.session_id) return
    setLoading(true)
    setError(null)
    try {
      const data = await submitTaskFeedback(session.session_id, {
        task_id: taskId,
        status: newStatus,
      })
      setSession(data)

      // Check if all tasks done
      const allDone = data.recovery_tasks?.length > 0 &&
        data.recovery_tasks.every(t => t.status === 'COMPLETED' || t.status === 'NOT_APPLICABLE')
      if (allDone) {
        setStep('summary')
      }
    } catch (err) {
      setError(err.message || 'Failed to update task status.')
    } finally {
      setLoading(false)
    }
  }

  // Step 4: Submit Blocked Task Feedback
  const handleBlockedFeedbackSubmit = async (feedbackPayload) => {
    if (!session?.session_id) return
    setLoading(true)
    setError(null)
    try {
      const data = await submitTaskFeedback(session.session_id, feedbackPayload)
      setSession(data)
      setBlockedTask(null)
    } catch (err) {
      setError(err.message || 'Failed to submit feedback.')
    } finally {
      setLoading(false)
    }
  }

  // Reset / Clear Session
  const handleReset = async () => {
    if (session?.session_id) {
      deleteRecoverySession(session.session_id).catch(() => {})
    }
    setSession(null)
    setStep('intake')
    setError(null)
    if (onClose) onClose()
  }

  const stepsList = [
    { id: 'intake', label: '1. Incident Intake' },
    { id: 'questionnaire', label: '2. Exposure Questionnaire' },
    { id: 'plan', label: '3. Action Plan & Tracking' },
    { id: 'summary', label: '4. Summary & Follow-Up' },
  ]

  return (
    <div className="bg-slate-900/90 border border-slate-800 rounded-xl sm:rounded-2xl p-4 sm:p-6 lg:p-8 shadow-2xl space-y-6 relative overflow-hidden">
      {/* Top Header & Reset Button */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 border-b border-slate-800 pb-4">
        <div>
          <span className="text-[11px] font-semibold uppercase tracking-wider text-cyan-400 block">
            Agentic AI Incident Response Engine
          </span>
          <h2 className="text-lg sm:text-xl font-bold text-white mt-0.5">
            Citizen Exposure Assessment & Personalized Recovery Plan
          </h2>
        </div>

        <div className="flex items-center gap-2">
          {session?.session_id && (
            <button
              type="button"
              onClick={handleReset}
              className="text-xs text-rose-400 hover:text-rose-300 font-medium px-3 py-1.5 rounded-lg border border-rose-900/60 hover:bg-rose-950/40 transition cursor-pointer"
            >
              Clear Session & Reset
            </button>
          )}
          {onClose && (
            <button
              type="button"
              onClick={onClose}
              className="p-1.5 rounded-lg text-slate-400 hover:text-white hover:bg-slate-800 transition"
              aria-label="Close recovery wizard"
            >
              <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M6 18L18 6M6 6l12 12" />
              </svg>
            </button>
          )}
        </div>
      </div>

      {/* Privacy Notice Banner */}
      <PrivacyNotice />

      {/* Progress Step Bar */}
      <div className="grid grid-cols-2 sm:grid-cols-4 gap-2 text-xs font-semibold">
        {stepsList.map((s, idx) => {
          const isActive = step === s.id
          const isPassed = stepsList.findIndex(x => x.id === step) > idx
          return (
            <div
              key={s.id}
              className={`p-2 rounded-lg border text-center transition ${
                isActive
                  ? 'bg-cyan-950/80 border-cyan-700 text-cyan-200'
                  : isPassed
                  ? 'bg-emerald-950/40 border-emerald-800/80 text-emerald-300'
                  : 'bg-slate-950/60 border-slate-800/80 text-slate-500'
              }`}
            >
              <span>{s.label}</span>
            </div>
          )
        })}
      </div>

      {/* Error Banner */}
      {error && (
        <div className="p-3.5 rounded-xl bg-rose-950/40 border border-rose-800 text-xs text-rose-200 flex items-center justify-between">
          <span>{error}</span>
          <button onClick={() => setError(null)} className="text-rose-400 hover:text-white font-bold text-xs ml-2">
            Dismiss
          </button>
        </div>
      )}

      {/* Step Content */}
      {step === 'intake' && (
        <IncidentIntakeForm
          initialUrl={initialUrl}
          initialService={initialService}
          onSubmit={handleIntakeSubmit}
          loading={loading}
        />
      )}

      {step === 'questionnaire' && (
        <ExposureQuestionnaire
          onSubmit={handleExposureSubmit}
          onBack={() => setStep('intake')}
          loading={loading}
        />
      )}

      {step === 'plan' && session && (
        <div className="space-y-6">
          {/* Exposure Risk Card */}
          {session.exposure_assessment && (
            <ExposureRiskCard assessment={session.exposure_assessment} />
          )}

          {/* Dynamic Replan Alert Banner */}
          <ReplanNotification
            planVersion={session.plan_version}
            replanCount={session.replan_count}
            replanReason={session.replan_reason}
          />

          {/* Action Tasks Section */}
          <div className="space-y-3">
            <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 border-b border-slate-800 pb-2">
              <h3 className="text-sm sm:text-base font-bold text-white flex items-center gap-2">
                <span>Personalized Recovery Tasks</span>
                <span className="text-xs font-mono text-cyan-400">
                  ({session.completed_task_ids?.length || 0}/{session.recovery_tasks?.length || 0} completed)
                </span>
              </h3>

              <span className="text-xs text-slate-400">
                Tasks sorted by urgency and execution dependencies
              </span>
            </div>

            <div className="space-y-3">
              {session.recovery_tasks?.map((task) => (
                <RecoveryTaskItem
                  key={task.task_id}
                  task={task}
                  onUpdateStatus={handleUpdateTaskStatus}
                  onReportBlocked={(t) => setBlockedTask(t)}
                />
              ))}
            </div>
          </div>

          {/* Demonstration / Audit Decision Trace */}
          <AgentDecisionTimeline
            decisionHistory={session.decision_history}
            stateVersion={session.state_version}
            currentAgentState={session.current_agent_state}
          />
        </div>
      )}

      {step === 'summary' && session && (
        <div className="space-y-6">
          <RecoverySummary session={session} onReset={handleReset} />
          <AgentDecisionTimeline
            decisionHistory={session.decision_history}
            stateVersion={session.state_version}
            currentAgentState={session.current_agent_state}
          />
        </div>
      )}

      {/* Blocked Task Modal Dialog */}
      {blockedTask && (
        <TaskFeedbackDialog
          task={blockedTask}
          currentPlanVersion={session?.plan_version}
          onSubmit={handleBlockedFeedbackSubmit}
          onClose={() => setBlockedTask(null)}
          loading={loading}
        />
      )}
    </div>
  )
}
