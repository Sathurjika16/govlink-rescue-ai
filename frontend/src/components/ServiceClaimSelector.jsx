import React, { useState } from 'react'

/**
 * ServiceClaimSelector - Optional citizen claim inputs
 * Allows users to state what service and payment method a suspicious link claims to represent.
 */
export default function ServiceClaimSelector({
  claimedService,
  setClaimedService,
  claimedPaymentMethod,
  setClaimedPaymentMethod,
  disabled = false,
}) {
  const [isOpen, setIsOpen] = useState(false)

  const serviceOptions = [
    { value: '', label: '-- No Claim / URL Only --' },
    { value: 'govpay_traffic_fines', label: 'GovPay Traffic Fine Settlement' },
    { value: 'sl_police_portal', label: 'Sri Lanka Police Notice / Traffic Fine' },
    { value: 'dmt_vehicle_services', label: 'Department of Motor Traffic (DMT)' },
    { value: 'gic_citizen_services', label: 'Government Information Centre (GIC)' },
    { value: 'sl_cert_cyber_reporting', label: 'Sri Lanka CERT Cyber Reporting' },
  ]

  const paymentOptions = [
    { value: '', label: '-- Unspecified / No Payment Requested --' },
    { value: 'lankapay', label: 'LankaPay / Verified Banking App' },
    { value: 'post_office_counter', label: 'Post Office Counter' },
    { value: 'divisional_secretariat_counter', label: 'Divisional Secretariat Counter' },
    { value: 'cryptocurrency', label: 'Cryptocurrency (USDT, Bitcoin)' },
    { value: 'personal_bank_transfer', label: 'Transfer to Personal Bank Account' },
    { value: 'gift_cards', label: 'Gift Card / Voucher Codes' },
    { value: 'whatsapp_direct_payment', label: 'WhatsApp / Telegram Direct Payment' },
  ]

  const hasClaims = Boolean(claimedService || claimedPaymentMethod)

  return (
    <div className="border border-slate-800 rounded-xl bg-slate-950/40 overflow-hidden transition">
      <button
        type="button"
        onClick={() => setIsOpen(!isOpen)}
        disabled={disabled}
        className="w-full px-4 py-3 flex items-center justify-between text-left text-xs sm:text-sm font-semibold text-slate-300 hover:text-cyan-400 transition cursor-pointer min-h-[44px]"
        aria-expanded={isOpen}
      >
        <span className="flex items-center gap-2">
          <svg className="w-4 h-4 text-cyan-400 shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2m-6 9l2 2 4-4" />
          </svg>
          <span>Optional: Cross-Check Claimed Government Service &amp; Payment Method</span>
          {hasClaims && (
            <span className="ml-1 px-1.5 py-0.5 rounded text-[10px] bg-cyan-950 text-cyan-400 border border-cyan-800">
              Claim Active
            </span>
          )}
        </span>
        <svg className={`w-4 h-4 text-slate-400 transition-transform ${isOpen ? 'rotate-180' : ''}`} fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M19 9l-7 7-7-7" />
        </svg>
      </button>

      {isOpen && (
        <div className="p-4 pt-1 border-t border-slate-800/80 space-y-3.5 bg-slate-950/70">
          <p className="text-[11px] text-slate-400 leading-relaxed">
            If an SMS or message claimed this link belongs to a specific department or demanded a specific payment method, select them below to detect documented procedural conflicts (e.g. demanding cryptocurrency for traffic fines).
          </p>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
            <div>
              <label htmlFor="claimed-service" className="block text-[11px] font-semibold uppercase tracking-wider text-slate-300 mb-1">
                Claimed Government Service
              </label>
              <select
                id="claimed-service"
                value={claimedService}
                onChange={(e) => setClaimedService(e.target.value)}
                disabled={disabled}
                className="w-full px-3 py-2 rounded-lg bg-slate-900 border border-slate-700 hover:border-slate-600 focus:border-cyan-500 text-xs text-slate-200 outline-none transition"
              >
                {serviceOptions.map((opt) => (
                  <option key={opt.value} value={opt.value}>
                    {opt.label}
                  </option>
                ))}
              </select>
            </div>

            <div>
              <label htmlFor="claimed-payment" className="block text-[11px] font-semibold uppercase tracking-wider text-slate-300 mb-1">
                Requested Payment Method
              </label>
              <select
                id="claimed-payment"
                value={claimedPaymentMethod}
                onChange={(e) => setClaimedPaymentMethod(e.target.value)}
                disabled={disabled}
                className="w-full px-3 py-2 rounded-lg bg-slate-900 border border-slate-700 hover:border-slate-600 focus:border-cyan-500 text-xs text-slate-200 outline-none transition"
              >
                {paymentOptions.map((opt) => (
                  <option key={opt.value} value={opt.value}>
                    {opt.label}
                  </option>
                ))}
              </select>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
