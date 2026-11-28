import React, { useState } from 'react'

export default function IncidentIntakeForm({ initialUrl = '', initialService = '', onSubmit, loading }) {
  const [channel, setChannel] = useState('sms')
  const [timing, setTiming] = useState('just_now')
  const [opened, setOpened] = useState(true)
  const [url, setUrl] = useState(initialUrl)

  const handleSubmit = (e) => {
    e.preventDefault()
    onSubmit({
      url: url.trim() || null,
      claimed_service: initialService || null,
      communication_channel: channel,
      incident_timing: timing,
      opened_message_or_link: opened,
    })
  }

  return (
    <form onSubmit={handleSubmit} className="space-y-4">
      <div className="border-b border-slate-800 pb-3">
        <h3 className="text-base font-bold text-white flex items-center gap-2">
          <span>Step 1: Incident Context</span>
          <span className="text-xs px-2 py-0.5 rounded-full bg-cyan-950 text-cyan-400 border border-cyan-800 font-mono">
            Intake
          </span>
        </h3>
        <p className="text-xs text-slate-400 mt-1">
          Tell the recovery agent how you received the suspicious message. A URL is optional.
        </p>
      </div>

      {/* Suspicious URL (Optional) */}
      <div>
        <label className="block text-xs font-semibold text-slate-300 mb-1">
          Suspicious URL / Link (Optional)
        </label>
        <input
          type="text"
          value={url}
          onChange={(e) => setUrl(e.target.value)}
          placeholder="e.g. http://govpay-trafficfines-online.com/pay"
          className="w-full px-3 py-2 rounded-lg bg-slate-950 border border-slate-800 text-xs text-white placeholder-slate-500 focus:outline-none focus:border-cyan-500 font-mono"
        />
        <p className="text-[11px] text-slate-400 mt-1">
          If you received an SMS or call without a web link, leave this field blank.
        </p>
      </div>

      {/* Grid: Channel & Timing */}
      <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
        <div>
          <label className="block text-xs font-semibold text-slate-300 mb-1">
            Communication Channel
          </label>
          <select
            value={channel}
            onChange={(e) => setChannel(e.target.value)}
            className="w-full px-3 py-2 rounded-lg bg-slate-950 border border-slate-800 text-xs text-white focus:outline-none focus:border-cyan-500"
          >
            <option value="sms">SMS Text Message (Most Common)</option>
            <option value="whatsapp">WhatsApp Message</option>
            <option value="phone_call">Phone Call / Voice Scam</option>
            <option value="email">Email</option>
            <option value="social_media">Social Media / Facebook / Telegram</option>
            <option value="website">Web Browser Pop-up</option>
            <option value="other">Other</option>
          </select>
        </div>

        <div>
          <label className="block text-xs font-semibold text-slate-300 mb-1">
            When Did This Happen?
          </label>
          <select
            value={timing}
            onChange={(e) => setTiming(e.target.value)}
            className="w-full px-3 py-2 rounded-lg bg-slate-950 border border-slate-800 text-xs text-white focus:outline-none focus:border-cyan-500"
          >
            <option value="just_now">Just Now (Within the last 15 minutes)</option>
            <option value="within_last_hour">Within the Last Hour</option>
            <option value="within_last_24_hours">Within the Last 24 Hours</option>
            <option value="more_than_24_hours_ago">More than 24 Hours Ago</option>
            <option value="unknown">Uncertain / Not Sure</option>
          </select>
        </div>
      </div>

      {/* Interaction Checkbox */}
      <div className="p-3 rounded-lg bg-slate-950/60 border border-slate-800/80">
        <label className="flex items-center gap-2.5 cursor-pointer text-xs text-slate-200">
          <input
            type="checkbox"
            checked={opened}
            onChange={(e) => setOpened(e.target.checked)}
            className="w-4 h-4 rounded text-cyan-600 bg-slate-900 border-slate-700 focus:ring-cyan-500 cursor-pointer"
          />
          <span className="font-medium">
            I opened or clicked on the message or web link
          </span>
        </label>
        <p className="text-[11px] text-slate-400 mt-1 ml-6.5">
          If you only received the notification and did not open or click it, uncheck this box.
        </p>
      </div>

      {/* Privacy Guard Notice */}
      <div className="p-3 rounded-lg bg-slate-950/40 border border-slate-800/60 text-[11px] text-slate-400">
        <span className="font-semibold text-slate-300">Privacy Protection:</span> GovLink Rescue AI never collects passwords, PINs, OTPs, or card numbers. All incident analysis is conducted strictly through structured selections.
      </div>

      {/* Submit Button */}
      <div className="pt-2 flex justify-end">
        <button
          type="submit"
          disabled={loading}
          className="w-full sm:w-auto inline-flex items-center justify-center gap-2 px-5 py-2.5 rounded-lg bg-cyan-600 hover:bg-cyan-500 active:bg-cyan-700 text-xs sm:text-sm font-semibold text-white transition shadow-md cursor-pointer disabled:opacity-50 min-h-[44px]"
        >
          {loading ? (
            <>
              <svg className="w-4 h-4 animate-spin" fill="none" viewBox="0 0 24 24">
                <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" />
                <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8v8H4z" />
              </svg>
              <span>Initializing Agent Session...</span>
            </>
          ) : (
            <>
              <span>Continue to Exposure Assessment</span>
              <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2.2" d="M14 5l7 7m0 0l-7 7m7-7H3" />
              </svg>
            </>
          )}
        </button>
      </div>
    </form>
  )
}
