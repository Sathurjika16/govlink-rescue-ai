import React, { useState, useEffect } from 'react'
import URLScanner from './components/URLScanner'
import RecoveryWizard from './components/recovery/RecoveryWizard'
import { checkBackendHealth, checkModelReadiness, checkRegistryStatus, getRecoveryStatus } from './services/api'

export default function App() {
  const [activeTab, setActiveTab] = useState('scanner') // 'scanner' | 'recovery'
  const [recoveryContext, setRecoveryContext] = useState({ url: '', service: '' })

  const [healthStatus, setHealthStatus] = useState({
    loading: true,
    healthy: false,
    data: null,
    error: null,
  })

  const [modelStatus, setModelStatus] = useState({
    loading: true,
    ready: false,
    data: null,
    error: null,
  })

  const [registryStatus, setRegistryStatus] = useState({
    loading: true,
    ready: false,
    data: null,
    error: null,
  })

  const [recoveryEngineStatus, setRecoveryEngineStatus] = useState({
    loading: true,
    ready: false,
    data: null,
    error: null,
  })

  const checkStatus = async () => {
    setHealthStatus(prev => ({ ...prev, loading: true, error: null }))
    setModelStatus(prev => ({ ...prev, loading: true, error: null }))
    setRegistryStatus(prev => ({ ...prev, loading: true, error: null }))
    setRecoveryEngineStatus(prev => ({ ...prev, loading: true, error: null }))

    // Parallel status checks across backend, model, registry, and recovery engine
    const [healthRes, modelRes, regRes, recRes] = await Promise.all([
      checkBackendHealth(),
      checkModelReadiness(),
      checkRegistryStatus(),
      getRecoveryStatus(),
    ])

    setHealthStatus({
      loading: false,
      healthy: healthRes.healthy,
      data: healthRes.data,
      error: healthRes.error,
    })

    setModelStatus({
      loading: false,
      ready: modelRes.ready,
      data: modelRes.data,
      error: modelRes.error,
    })

    setRegistryStatus({
      loading: false,
      ready: regRes.ready,
      data: regRes.data,
      error: regRes.error,
    })

    setRecoveryEngineStatus({
      loading: false,
      ready: recRes.ready,
      data: recRes.data,
      error: recRes.error,
    })
  }

  useEffect(() => {
    checkStatus()
  }, [])

  const allOperational = healthStatus.healthy && modelStatus.ready && registryStatus.ready && recoveryEngineStatus.ready

  return (
    <div className="min-h-screen bg-slate-950 text-slate-100 flex flex-col font-sans antialiased overflow-x-hidden selection:bg-cyan-500 selection:text-white">
      {/* Top Navigation */}
      <header className="border-b border-slate-800/80 bg-slate-900/80 backdrop-blur sticky top-0 z-50">
        <div className="max-w-7xl mx-auto px-3 sm:px-6 lg:px-8 h-14 sm:h-16 flex items-center justify-between gap-2">
          {/* Brand Identity */}
          <div className="flex items-center space-x-2.5 sm:space-x-3 min-w-0">
            <div className="w-8 h-8 sm:w-10 sm:h-10 rounded-lg sm:rounded-xl bg-gradient-to-tr from-cyan-500 to-blue-600 flex items-center justify-center shadow-md shadow-cyan-500/20 font-bold text-sm sm:text-base text-white shrink-0">
              GL
            </div>
            <div className="flex items-center min-w-0">
              <span className="font-extrabold text-base sm:text-lg md:text-xl tracking-tight bg-gradient-to-r from-cyan-400 to-blue-500 bg-clip-text text-transparent whitespace-nowrap">
                GovLink Rescue AI
              </span>
              <span className="hidden sm:inline-block ml-2.5 px-2 py-0.5 text-[11px] sm:text-xs font-medium rounded-full bg-cyan-950 text-cyan-400 border border-cyan-800 whitespace-nowrap">
                Phase 4: Agentic AI Active
              </span>
            </div>
          </div>

          {/* Desktop/Tablet Team Labels (Hidden on small mobile screens to prevent wrapping) */}
          <div className="hidden sm:flex items-center space-x-3 text-xs sm:text-sm text-slate-400 shrink-0">
            <span className="font-medium text-slate-300">Team TriNex</span>
            <span className="text-slate-700">|</span>
            <span className="text-slate-400">InnovaX 1.0</span>
          </div>
        </div>
      </header>

      {/* Main Content Area */}
      <main className="flex-1 max-w-7xl w-full mx-auto px-3 sm:px-6 lg:px-8 py-6 sm:py-10 space-y-6 sm:space-y-10">
        {/* Hero Section */}
        <div className="text-center space-y-3.5 sm:space-y-5 max-w-3xl mx-auto pt-1 sm:pt-2">
          <div className="inline-flex items-center gap-1.5 sm:gap-2 px-3 py-1 rounded-full bg-blue-950/70 border border-blue-800/80 text-blue-300 text-[11px] sm:text-xs shadow-sm max-w-full">
            <span className="w-1.5 h-1.5 sm:w-2 sm:h-2 rounded-full bg-blue-400 animate-pulse shrink-0"></span>
            <span className="truncate">Sri Lankan Citizen Cyber-Defense &amp; Service Verification</span>
          </div>

          <h1 className="text-2xl sm:text-4xl md:text-5xl font-black tracking-tight text-white leading-tight sm:leading-tight">
            Shielding Citizens from <span className="sm:hidden"> </span><br className="hidden sm:inline" />
            <span className="bg-gradient-to-r from-cyan-400 via-sky-300 to-blue-500 bg-clip-text text-transparent">
              Impersonation Scams
            </span>
          </h1>

          <p className="text-slate-400 text-xs sm:text-base md:text-lg max-w-2xl mx-auto leading-relaxed px-1 sm:px-0">
            Detect fraudulent government services (e.g. fake GovPay traffic fine notices), cross-check official Sri Lankan registries, and verify legitimate statutory payment procedures.
          </p>

          {/* Mobile-only team label banner (repositioned from navbar) */}
          <div className="flex sm:hidden items-center justify-center gap-2 text-[11px] text-slate-400 pt-0.5">
            <span className="px-2 py-0.5 rounded-full bg-slate-900 border border-slate-800 text-slate-300 font-medium">Team TriNex</span>
            <span className="text-slate-600">•</span>
            <span className="px-2 py-0.5 rounded-full bg-slate-900 border border-slate-800 text-slate-400">InnovaX 1.0</span>
          </div>

          {/* Module Switcher Tabs: Scanner vs Recovery Engine */}
          <div className="flex items-center justify-center gap-2 max-w-md mx-auto pt-2">
            <div className="w-full p-1 rounded-xl bg-slate-900 border border-slate-800 flex items-center gap-1 shadow-inner">
              <button
                type="button"
                onClick={() => setActiveTab('scanner')}
                className={`flex-1 py-2 px-3 rounded-lg text-xs sm:text-sm font-bold transition flex items-center justify-center gap-1.5 cursor-pointer ${
                  activeTab === 'scanner'
                    ? 'bg-cyan-600 text-white shadow-md'
                    : 'text-slate-400 hover:text-white'
                }`}
              >
                <svg className="w-4 h-4 shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
                </svg>
                <span>URL Scanner</span>
              </button>

              <button
                type="button"
                onClick={() => setActiveTab('recovery')}
                className={`flex-1 py-2 px-3 rounded-lg text-xs sm:text-sm font-bold transition flex items-center justify-center gap-1.5 cursor-pointer ${
                  activeTab === 'recovery'
                    ? 'bg-cyan-600 text-white shadow-md'
                    : 'text-slate-400 hover:text-white'
                }`}
              >
                <svg className="w-4 h-4 shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M9 12l2 2 4-4m5.618-4.016A11.955 11.955 0 0112 2.944a11.955 11.955 0 01-8.618 3.04A12.02 12.02 0 003 9c0 5.591 3.824 10.29 9 11.622 5.176-1.332 9-6.03 9-11.622 0-1.042-.133-2.052-.382-3.016z" />
                </svg>
                <span>Recovery Engine</span>
              </button>
            </div>
          </div>
        </div>

        {/* Core Interactive Tool: Phishing Scanner or Recovery Wizard */}
        {activeTab === 'scanner' ? (
          <URLScanner
            onStartRecovery={(ctx) => {
              setRecoveryContext(ctx)
              setActiveTab('recovery')
            }}
          />
        ) : (
          <RecoveryWizard
            initialUrl={recoveryContext.url}
            initialService={recoveryContext.service}
            onClose={() => setActiveTab('scanner')}
          />
        )}

        {/* System Health, ML Model & Registry Status Card */}
        <section aria-labelledby="status-heading" className="bg-slate-900/90 border border-slate-800 rounded-xl sm:rounded-2xl p-4 sm:p-6 lg:p-8 shadow-xl relative overflow-hidden">
          <div className="absolute top-0 right-0 transform translate-x-8 -translate-y-8 w-48 h-48 bg-cyan-500/10 rounded-full blur-3xl pointer-events-none"></div>

          {/* Card Header & Accessible Re-check Action */}
          <div className="flex flex-col sm:flex-row items-stretch sm:items-center justify-between gap-4 border-b border-slate-800 pb-5 sm:pb-6">
            <div className="min-w-0 flex-1">
              <h2 id="status-heading" className="text-lg sm:text-xl font-bold text-white flex items-center gap-2">
                <span>System Health &amp; Verification Engines</span>
                <span className={`inline-block w-2.5 h-2.5 rounded-full shrink-0 ${
                  allOperational ? 'bg-emerald-500 animate-pulse' : 'bg-amber-500'
                }`}></span>
              </h2>
              <div className="text-xs sm:text-sm text-slate-400 mt-1.5 flex flex-wrap items-baseline gap-1.5 leading-normal">
                <span className="shrink-0 text-slate-300 font-medium">Dual-Engine Gateway:</span>
                <code className="text-cyan-400 bg-slate-950 px-2 py-0.5 rounded text-[11px] sm:text-xs font-mono border border-slate-800 break-all inline-block">
                  POST /api/v1/scan-url
                </code>
              </div>
            </div>

            {/* Re-check Button: Full-width on mobile with 44px min touch target */}
            <button
              onClick={checkStatus}
              disabled={healthStatus.loading || modelStatus.loading || registryStatus.loading}
              className="w-full sm:w-auto inline-flex items-center justify-center gap-2 px-4 py-2.5 rounded-lg bg-slate-800 hover:bg-slate-700 active:bg-slate-600 text-xs sm:text-sm font-semibold text-slate-200 transition border border-slate-700 hover:border-slate-600 disabled:opacity-50 shrink-0 cursor-pointer min-h-[44px] shadow-sm"
              aria-label="Re-check system, model, and registry status"
            >
              <svg className={`w-3.5 h-3.5 text-cyan-400 shrink-0 ${(healthStatus.loading || modelStatus.loading || registryStatus.loading) ? 'animate-spin' : ''}`} fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2.2" d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15" />
              </svg>
              <span>{(healthStatus.loading || modelStatus.loading || registryStatus.loading) ? 'Auditing Engines...' : 'Re-check Engines'}</span>
            </button>
          </div>

          {/* Responsive Status Cards Grid (5 Columns) */}
          <div className="mt-5 sm:mt-6 grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-3 sm:gap-4">
            <div className="bg-slate-950/70 border border-slate-800/80 rounded-lg sm:rounded-xl p-3.5 sm:p-4 min-w-0">
              <span className="text-[11px] sm:text-xs text-slate-400 uppercase tracking-wider font-semibold block">FastAPI Engine</span>
              <div className="mt-1.5 flex items-center gap-2">
                {healthStatus.loading ? (
                  <span className="text-slate-400 text-xs sm:text-sm flex items-center gap-1.5">
                    <span className="w-2 h-2 rounded-full bg-slate-500 animate-ping"></span>
                    Pinging API...
                  </span>
                ) : healthStatus.healthy ? (
                  <span className="text-emerald-400 font-bold text-sm sm:text-base flex items-center gap-1.5">
                    <span className="w-2 h-2 rounded-full bg-emerald-400 shrink-0"></span>
                    Healthy (200 OK)
                  </span>
                ) : (
                  <span className="text-amber-400 font-bold text-xs sm:text-sm flex items-center gap-1.5">
                    <span className="w-2 h-2 rounded-full bg-amber-400 shrink-0"></span>
                    Backend Standby
                  </span>
                )}
              </div>
            </div>

            <div className="bg-slate-950/70 border border-slate-800/80 rounded-lg sm:rounded-xl p-3.5 sm:p-4 min-w-0">
              <span className="text-[11px] sm:text-xs text-slate-400 uppercase tracking-wider font-semibold block">ML Random Forest</span>
              <div className="mt-1.5 flex items-center gap-2">
                {modelStatus.loading ? (
                  <span className="text-slate-400 text-xs sm:text-sm flex items-center gap-1.5">
                    <span className="w-2 h-2 rounded-full bg-slate-500 animate-ping"></span>
                    Probing Model...
                  </span>
                ) : modelStatus.ready ? (
                  <span className="text-cyan-400 font-bold text-xs sm:text-sm flex items-center gap-1.5 truncate" title="Random Forest (150 trees)">
                    <span className="w-2 h-2 rounded-full bg-cyan-400 shrink-0"></span>
                    v1.0.0 (150 Trees)
                  </span>
                ) : (
                  <span className="text-amber-400 font-bold text-xs sm:text-sm flex items-center gap-1.5">
                    <span className="w-2 h-2 rounded-full bg-amber-400 shrink-0"></span>
                    Model Offline
                  </span>
                )}
              </div>
            </div>

            <div className="bg-slate-950/70 border border-slate-800/80 rounded-lg sm:rounded-xl p-3.5 sm:p-4 min-w-0">
              <span className="text-[11px] sm:text-xs text-slate-400 uppercase tracking-wider font-semibold block">Official Registry</span>
              <div className="mt-1.5 flex items-center gap-2">
                {registryStatus.loading ? (
                  <span className="text-slate-400 text-xs sm:text-sm flex items-center gap-1.5">
                    <span className="w-2 h-2 rounded-full bg-slate-500 animate-ping"></span>
                    Auditing Records...
                  </span>
                ) : registryStatus.ready ? (
                  <span className="text-emerald-400 font-bold text-xs sm:text-sm flex items-center gap-1.5 truncate">
                    <span className="w-2 h-2 rounded-full bg-emerald-400 shrink-0"></span>
                    v{registryStatus.data?.version || '1.0.0'} ({registryStatus.data?.total_services || 6} Services)
                  </span>
                ) : (
                  <span className="text-amber-400 font-bold text-xs sm:text-sm flex items-center gap-1.5">
                    <span className="w-2 h-2 rounded-full bg-amber-400 shrink-0"></span>
                    Registry Standby
                  </span>
                )}
              </div>
            </div>

            <div className="bg-slate-950/70 border border-slate-800/80 rounded-lg sm:rounded-xl p-3.5 sm:p-4 min-w-0">
              <span className="text-[11px] sm:text-xs text-slate-400 uppercase tracking-wider font-semibold block">Recovery Engine</span>
              <div className="mt-1.5 flex items-center gap-2">
                {recoveryEngineStatus.loading ? (
                  <span className="text-slate-400 text-xs sm:text-sm flex items-center gap-1.5">
                    <span className="w-2 h-2 rounded-full bg-slate-500 animate-ping"></span>
                    Loading Engine...
                  </span>
                ) : recoveryEngineStatus.ready ? (
                  <span className="text-cyan-400 font-bold text-xs sm:text-sm flex items-center gap-1.5 truncate">
                    <span className="w-2 h-2 rounded-full bg-cyan-400 shrink-0"></span>
                    v1.0.0 (12 Playbooks) Ready
                  </span>
                ) : (
                  <span className="text-amber-400 font-bold text-xs sm:text-sm flex items-center gap-1.5">
                    <span className="w-2 h-2 rounded-full bg-amber-400 shrink-0"></span>
                    Engine Offline
                  </span>
                )}
              </div>
            </div>

            <div className="bg-slate-950/70 border border-slate-800/80 rounded-lg sm:rounded-xl p-3.5 sm:p-4 min-w-0">
              <span className="text-[11px] sm:text-xs text-slate-400 uppercase tracking-wider font-semibold block">Frontend Architecture</span>
              <div className="mt-1.5 text-cyan-400 font-semibold text-xs sm:text-sm truncate">
                React 19 + Vite + Tailwind
              </div>
            </div>
          </div>

          {(healthStatus.error || modelStatus.error || registryStatus.error) && (
            <div className="mt-4 p-3 bg-amber-950/40 border border-amber-900/60 rounded-lg text-amber-200 text-xs leading-relaxed">
              <strong className="text-amber-100">Notice: </strong>
              {healthStatus.error || modelStatus.error || registryStatus.error}. To start the backend server, run:{' '}
              <code className="bg-black/60 px-1.5 py-0.5 rounded text-amber-300 font-mono text-[11px] break-all inline-block mt-1 sm:mt-0">
                .\backend\venv\Scripts\python.exe -m uvicorn app.main:app --app-dir backend --reload --port 8000
              </code>
            </div>
          )}
        </section>

        {/* Phase Architecture Roadmap */}
        <section aria-labelledby="roadmap-heading" className="space-y-3 sm:space-y-4">
          <h2 id="roadmap-heading" className="text-lg sm:text-xl font-bold text-white">
            Architecture Roadmap
          </h2>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-3.5 sm:gap-6">
            <div className="bg-slate-900/80 border border-cyan-800/60 rounded-xl p-4 sm:p-5 hover:border-cyan-700 transition relative overflow-hidden">
              <div className="w-7 h-7 sm:w-8 sm:h-8 rounded-lg bg-cyan-950 border border-cyan-700 text-cyan-400 flex items-center justify-center font-bold text-xs sm:text-sm mb-2.5 sm:mb-3">
                01
              </div>
              <div className="flex items-center gap-2">
                <h3 className="font-bold text-white text-sm sm:text-base">Impersonation Detection</h3>
                <span className="text-[10px] uppercase font-bold px-1.5 py-0.5 rounded bg-emerald-950 border border-emerald-800 text-emerald-400">
                  Active
                </span>
              </div>
              <p className="text-xs text-slate-400 mt-1.5 sm:mt-2 leading-relaxed">
                Pre-visit URL feature extractor with 150-tree Random Forest classifier predicting phishing probability and flagging spoofed Sri Lankan government domains.
              </p>
            </div>

            <div className="bg-slate-900/80 border border-blue-800/80 rounded-xl p-4 sm:p-5 hover:border-blue-700 transition relative overflow-hidden">
              <div className="w-7 h-7 sm:w-8 sm:h-8 rounded-lg bg-blue-950 border border-blue-700 text-blue-400 flex items-center justify-center font-bold text-xs sm:text-sm mb-2.5 sm:mb-3">
                02
              </div>
              <div className="flex items-center gap-2">
                <h3 className="font-bold text-white text-base">Evidence Verification</h3>
                <span className="text-[10px] uppercase font-bold px-1.5 py-0.5 rounded bg-cyan-950 border border-cyan-800 text-cyan-400">
                  Phase 3 Active
                </span>
              </div>
              <p className="text-xs text-slate-400 mt-1.5 sm:mt-2 leading-relaxed">
                Evidence-backed Sri Lankan registry cross-checking exact hostnames, claimed services, and legitimate payment procedures against authoritative statutory records.
              </p>
            </div>

            <div className="bg-slate-900/80 border border-slate-800 rounded-xl p-4 sm:p-5 hover:border-slate-700 transition">
              <div className="w-7 h-7 sm:w-8 sm:h-8 rounded-lg bg-purple-950 border border-purple-800 text-purple-400 flex items-center justify-center font-bold text-xs sm:text-sm mb-2.5 sm:mb-3">
                03
              </div>
              <div className="flex items-center gap-2">
                <h3 className="font-bold text-white text-base">Agentic Recovery Playbook</h3>
                <span className="text-[10px] uppercase font-bold px-1.5 py-0.5 rounded bg-slate-800 text-slate-400">
                  Phase 4 Next
                </span>
              </div>
              <p className="text-xs text-slate-400 mt-1.5 sm:mt-2 leading-relaxed">
                Stateful agent tracking recovery steps: bank freeze alerts, Sri Lanka CERT complaints, and personalized dispute action plans.
              </p>
            </div>
          </div>
        </section>
      </main>

      {/* Footer */}
      <footer className="border-t border-slate-900 bg-slate-950 py-5 sm:py-6 px-4 text-center text-xs text-slate-500">
        <div className="max-w-7xl mx-auto flex flex-col sm:flex-row items-center justify-center gap-1 sm:gap-2">
          <span>GovLink Rescue AI &copy; 2026</span>
          <span className="hidden sm:inline text-slate-700">|</span>
          <span>Team TriNex</span>
          <span className="hidden sm:inline text-slate-700">|</span>
          <span>InnovaX Agentic AI Competition</span>
          <span className="hidden sm:inline text-slate-700">|</span>
          <span>University of Peradeniya</span>
        </div>
      </footer>
    </div>
  )
}
