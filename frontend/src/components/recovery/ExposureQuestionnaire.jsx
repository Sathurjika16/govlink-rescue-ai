import React, { useState } from 'react'

export default function ExposureQuestionnaire({ onSubmit, onBack, loading }) {
  const [categories, setCategories] = useState([])
  const [bankName, setBankName] = useState('')
  const [openedLink, setOpenedLink] = useState(true)
  const [submittedInfo, setSubmittedInfo] = useState(false)
  const [madePayment, setMadePayment] = useState(false)
  const [downloadedApp, setDownloadedApp] = useState(false)
  const [observedUnauthorized, setObservedUnauthorized] = useState(false)

  const toggleCategory = (catId) => {
    setCategories((prev) => {
      const exists = prev.includes(catId)
      let next = exists ? prev.filter((c) => c !== catId) : [...prev, catId]

      // Sync boolean flags based on categories
      if (['entered_card_details', 'entered_banking_credentials', 'shared_otp_code', 'shared_pin', 'entered_nic_identity', 'entered_name_contact', 'entered_account_credentials'].some(c => next.includes(c))) {
        setSubmittedInfo(true)
      }
      if (next.includes('transferred_money') || next.includes('observed_unauthorized_transactions')) {
        setMadePayment(true)
      }
      if (next.includes('downloaded_app') || next.includes('installed_app') || next.includes('granted_permissions') || next.includes('granted_remote_access')) {
        setDownloadedApp(true)
      }
      if (next.includes('observed_unauthorized_transactions')) {
        setObservedUnauthorized(true)
      }
      return next
    })
  }

  const handleOnlyMessageReceived = () => {
    setCategories(['received_message_only'])
    setOpenedLink(false)
    setSubmittedInfo(false)
    setMadePayment(false)
    setDownloadedApp(false)
    setObservedUnauthorized(false)
  }

  const handleSubmit = (e) => {
    e.preventDefault()
    let finalCategories = [...categories]
    if (finalCategories.length === 0) {
      finalCategories = ['unsure_exposure']
    }
    onSubmit({
      exposure_categories: finalCategories,
      opened_message_or_link: openedLink,
      submitted_information: submittedInfo,
      made_payment: madePayment,
      downloaded_app: downloadedApp,
      observed_unauthorized_activity: observedUnauthorized,
      bank_name: bankName.trim() || null,
    })
  }

  const hasFinancialExposure = categories.some((c) =>
    ['entered_card_details', 'entered_banking_credentials', 'shared_otp_code', 'shared_pin', 'transferred_money', 'observed_unauthorized_transactions'].includes(c)
  )

  const hasAppExposure = categories.some((c) =>
    ['downloaded_app', 'installed_app', 'granted_permissions', 'granted_remote_access'].includes(c)
  )

  return (
    <form onSubmit={handleSubmit} className="space-y-5">
      <div className="border-b border-slate-800 pb-3 flex items-center justify-between">
        <div>
          <h3 className="text-base font-bold text-white flex items-center gap-2">
            <span>Step 2: Exposure Assessment</span>
            <span className="text-xs px-2 py-0.5 rounded-full bg-cyan-950 text-cyan-400 border border-cyan-800 font-mono">
              Questionnaire
            </span>
          </h3>
          <p className="text-xs text-slate-400 mt-1">
            Select what happened during this incident. Select all that apply.
          </p>
        </div>

        <button
          type="button"
          onClick={handleOnlyMessageReceived}
          className="text-xs text-cyan-400 hover:text-cyan-300 underline font-medium cursor-pointer"
        >
          I only received message (No clicks)
        </button>
      </div>

      {/* Section 1: Interaction & Form Submissions */}
      <div className="space-y-2">
        <label className="text-xs font-bold text-cyan-400 uppercase tracking-wider block">
          A. Information Submitted on Website or Form
        </label>

        <div className="grid grid-cols-1 sm:grid-cols-2 gap-2.5 text-xs">
          {[
            { id: 'clicked_link_only', label: 'Clicked or opened link only (No data typed)' },
            { id: 'entered_name_contact', label: 'Entered Name, Phone Number, or Email' },
            { id: 'entered_nic_identity', label: 'Entered National Identity Card (NIC) / DOB / Address' },
            { id: 'entered_account_credentials', label: 'Entered Account Password (Email / Social Media)' },
            { id: 'entered_banking_credentials', label: 'Entered Online / Mobile Banking Username or Password' },
            { id: 'entered_card_details', label: 'Entered Debit or Credit Card Number / Expiry / CVV' },
            { id: 'shared_otp_code', label: 'Entered or shared SMS OTP / Verification Code', highlight: true },
            { id: 'shared_pin', label: 'Entered or shared ATM PIN / Card PIN', highlight: true },
          ].map((item) => (
            <label
              key={item.id}
              className={`p-3 rounded-lg border flex items-start gap-2.5 cursor-pointer transition ${
                categories.includes(item.id)
                  ? (item.highlight ? 'bg-rose-950/60 border-rose-800 text-rose-200' : 'bg-cyan-950/40 border-cyan-800 text-white')
                  : 'bg-slate-950/60 border-slate-800/80 text-slate-300 hover:border-slate-700'
              }`}
            >
              <input
                type="checkbox"
                checked={categories.includes(item.id)}
                onChange={() => toggleCategory(item.id)}
                className="w-4 h-4 rounded text-cyan-600 bg-slate-900 border-slate-700 focus:ring-cyan-500 mt-0.5 cursor-pointer shrink-0"
              />
              <span className="font-medium leading-relaxed">{item.label}</span>
            </label>
          ))}
        </div>
      </div>

      {/* Conditional Financial Follow-up Section */}
      <div className="space-y-2">
        <label className="text-xs font-bold text-rose-400 uppercase tracking-wider block flex items-center justify-between">
          <span>B. Financial Activity & Charges</span>
          {hasFinancialExposure && (
            <span className="text-[10px] text-rose-300 font-mono px-2 py-0.5 rounded bg-rose-950 border border-rose-800">
              High / Critical Concern
            </span>
          )}
        </label>

        <div className="grid grid-cols-1 sm:grid-cols-2 gap-2.5 text-xs">
          {[
            { id: 'transferred_money', label: 'I made a payment or transferred money to an account' },
            { id: 'observed_unauthorized_transactions', label: 'Unauthorized transactions / SMS charge alerts appeared', highlight: true },
          ].map((item) => (
            <label
              key={item.id}
              className={`p-3 rounded-lg border flex items-start gap-2.5 cursor-pointer transition ${
                categories.includes(item.id)
                  ? 'bg-rose-950/60 border-rose-800 text-rose-200'
                  : 'bg-slate-950/60 border-slate-800/80 text-slate-300 hover:border-slate-700'
              }`}
            >
              <input
                type="checkbox"
                checked={categories.includes(item.id)}
                onChange={() => toggleCategory(item.id)}
                className="w-4 h-4 rounded text-rose-600 bg-slate-900 border-slate-700 focus:ring-rose-500 mt-0.5 cursor-pointer shrink-0"
              />
              <span className="font-medium leading-relaxed">{item.label}</span>
            </label>
          ))}
        </div>

        {/* Optional Bank Name for Customized Hotline Guidance */}
        {hasFinancialExposure && (
          <div className="p-3 rounded-lg bg-slate-950 border border-slate-800 mt-2">
            <label className="block text-xs font-semibold text-slate-200 mb-1">
              Your Bank's Name (Optional – to customize official hotline guidance)
            </label>
            <input
              type="text"
              value={bankName}
              onChange={(e) => setBankName(e.target.value)}
              placeholder="e.g. Bank of Ceylon, Commercial Bank, People's Bank, Sampath Bank, HNB"
              className="w-full px-3 py-1.5 rounded-lg bg-slate-900 border border-slate-700 text-xs text-white placeholder-slate-500 focus:outline-none focus:border-cyan-500"
            />
            <p className="text-[11px] text-slate-400 mt-1">
              Never enter your account number. Just the bank's name is needed.
            </p>
          </div>
        )}
      </div>

      {/* Section C: App Downloads & Device Permissions */}
      <div className="space-y-2">
        <label className="text-xs font-bold text-amber-400 uppercase tracking-wider block">
          C. Application Downloads & Device Access
        </label>

        <div className="grid grid-cols-1 sm:grid-cols-2 gap-2.5 text-xs">
          {[
            { id: 'downloaded_app', label: 'Downloaded a file or application (.apk / .exe)' },
            { id: 'installed_app', label: 'Installed the application on my phone or computer' },
            { id: 'granted_permissions', label: 'Granted SMS, accessibility, or admin permissions' },
            { id: 'granted_remote_access', label: 'Installed AnyDesk / TeamViewer / Remote screen tool', highlight: true },
          ].map((item) => (
            <label
              key={item.id}
              className={`p-3 rounded-lg border flex items-start gap-2.5 cursor-pointer transition ${
                categories.includes(item.id)
                  ? 'bg-amber-950/60 border-amber-800 text-amber-200'
                  : 'bg-slate-950/60 border-slate-800/80 text-slate-300 hover:border-slate-700'
              }`}
            >
              <input
                type="checkbox"
                checked={categories.includes(item.id)}
                onChange={() => toggleCategory(item.id)}
                className="w-4 h-4 rounded text-amber-600 bg-slate-900 border-slate-700 focus:ring-amber-500 mt-0.5 cursor-pointer shrink-0"
              />
              <span className="font-medium leading-relaxed">{item.label}</span>
            </label>
          ))}
        </div>
      </div>

      {/* Uncertainty Checkbox */}
      <div className="p-3 rounded-lg bg-slate-950/80 border border-slate-800 flex items-center justify-between">
        <label className="flex items-center gap-2 cursor-pointer text-xs text-slate-300">
          <input
            type="checkbox"
            checked={categories.includes('unsure_exposure')}
            onChange={() => toggleCategory('unsure_exposure')}
            className="w-4 h-4 rounded text-slate-400 bg-slate-900 border-slate-700"
          />
          <span>I am not completely sure what information was accessed or submitted</span>
        </label>
        <span className="text-[11px] text-slate-400">Precautionary plan will be generated</span>
      </div>

      {/* Action Buttons */}
      <div className="pt-2 flex flex-col sm:flex-row items-center justify-between gap-3">
        <button
          type="button"
          onClick={onBack}
          className="w-full sm:w-auto px-4 py-2.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-xs font-semibold text-slate-300 transition"
        >
          Back to Intake
        </button>

        <button
          type="submit"
          disabled={loading}
          className="w-full sm:w-auto inline-flex items-center justify-center gap-2 px-6 py-2.5 rounded-lg bg-cyan-600 hover:bg-cyan-500 active:bg-cyan-700 text-xs sm:text-sm font-semibold text-white transition shadow-md cursor-pointer disabled:opacity-50 min-h-[44px]"
        >
          {loading ? (
            <>
              <svg className="w-4 h-4 animate-spin" fill="none" viewBox="0 0 24 24">
                <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" />
                <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8v8H4z" />
              </svg>
              <span>Generating Personalized Recovery Plan...</span>
            </>
          ) : (
            <>
              <span>Generate Recovery Plan</span>
              <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2.2" d="M9 5l7 7-7 7" />
              </svg>
            </>
          )}
        </button>
      </div>
    </form>
  )
}
