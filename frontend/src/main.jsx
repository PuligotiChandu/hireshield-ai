import React, { useState } from 'react'
import { createRoot } from 'react-dom/client'
import { ShieldCheck, Search, AlertTriangle, Link2, FileText, Activity, LockKeyhole, ArrowUpRight, Upload, Download, Image } from 'lucide-react'
import './style.css'

const API = import.meta.env.VITE_API_URL || (import.meta.env.DEV ? 'http://127.0.0.1:8000' : '')
const samples = [
  {
    label: 'Upfront payment example',
    text: 'Congratulations! You are selected for our software developer role. Pay ₹2,000 registration fee through Google Pay immediately to receive your joining letter. Send your Aadhaar and bank details.'
  },
  {
    label: 'Ordinary recruitment example',
    text: 'Thank you for applying. Your technical interview is scheduled for Monday at 10 AM. Please review the job description and attend through the meeting link sent from our official careers portal.'
  },
  {
    label: 'Urgent impersonation example',
    text: 'Official HR department: verify your identity immediately on this shortened link or your guaranteed selection will be cancelled today.'
  }
]

function App() {
  const [text, setText] = useState('')
  const [result, setResult] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [tab, setTab] = useState('analyzer')
  const [uploadFile, setUploadFile] = useState(null)
  const [extractedText, setExtractedText] = useState('')

  async function analyze() {
    if (text.trim().length < 10) { setError('Enter a job description or recruiter message (at least 10 characters).'); return }
    setLoading(true); setError(''); setResult(null)
    try {
      const res = await fetch(`${API}/api/v1/analyze`, {
        method: 'POST', headers: {'Content-Type':'application/json'}, body: JSON.stringify({text})
      })
      const data = await res.json()
      if (!res.ok) throw new Error(data.detail || 'Analysis failed')
      setResult(data)
    } catch (e) {
      setError(`${e.message}. Make sure the FastAPI backend is running on port 8000.`)
    } finally { setLoading(false) }
  }

  async function analyzeFile() {
    if (!uploadFile) { setError('Choose a PDF or image file first.'); return }
    setLoading(true); setError(''); setResult(null); setExtractedText('')
    try {
      const form = new FormData()
      form.append('file', uploadFile)
      const res = await fetch(`${API}/api/v1/analyze-file`, { method: 'POST', body: form })
      const data = await res.json()
      if (!res.ok) throw new Error(data.detail || 'File analysis failed')
      setResult(data)
      setExtractedText(data.extracted_text || '')
    } catch (e) {
      setError(`${e.message}. Make sure the FastAPI backend is running on port 8000 and file dependencies are installed.`)
    } finally { setLoading(false) }
  }

  async function exportPdf() {
    if (!result) return
    try {
      const res = await fetch(`${API}/api/v1/export/pdf`, {
        method: 'POST',
        headers: {'Content-Type':'application/json'},
        body: JSON.stringify({filename: 'hireshield-analysis.pdf', result})
      })
      if (!res.ok) throw new Error('PDF export failed')
      const blob = await res.blob()
      const url = URL.createObjectURL(blob)
      const link = document.createElement('a')
      link.href = url
      link.download = 'hireshield-analysis.pdf'
      link.click()
      URL.revokeObjectURL(url)
    } catch (e) {
      setError(e.message)
    }
  }

  function exportImage() {
    if (!result) return
    const canvas = document.createElement('canvas')
    canvas.width = 1000
    canvas.height = 700
    const ctx = canvas.getContext('2d')
    ctx.fillStyle = '#0b1020'
    ctx.fillRect(0, 0, canvas.width, canvas.height)
    ctx.fillStyle = '#62e3bf'
    ctx.fillRect(0, 0, canvas.width, 12)
    ctx.fillStyle = '#e9edf4'
    ctx.font = 'bold 38px Arial'
    ctx.fillText('HireShield AI Analysis', 55, 82)
    ctx.font = '20px Arial'
    ctx.fillStyle = '#9ba9bc'
    ctx.fillText(`Risk score: ${result.risk_score}/100`, 55, 135)
    ctx.fillText(`Risk level: ${String(result.risk_level).toUpperCase()}`, 55, 165)
    ctx.fillStyle = '#e9edf4'
    ctx.font = 'bold 24px Arial'
    ctx.fillText(result.verdict || '', 55, 215)

    ctx.font = 'bold 20px Arial'
    ctx.fillText('Detected signals', 55, 270)
    ctx.font = '17px Arial'
    ctx.fillStyle = '#b9c5d6'
    let y = 305
    if (!result.signals?.length) {
      ctx.fillText('No configured rule matched this message.', 55, y)
      y += 35
    } else {
      result.signals.slice(0, 5).forEach(signal => {
        ctx.fillText(`${signal.name} (${signal.severity})`, 55, y)
        y += 32
      })
    }

    ctx.fillStyle = '#e9edf4'
    ctx.font = 'bold 20px Arial'
    ctx.fillText('Recommended actions', 55, y + 18)
    ctx.font = '16px Arial'
    ctx.fillStyle = '#b9c5d6'
    y += 55
    result.recommendations.slice(0, 4).forEach((recommendation, index) => {
      ctx.fillText(`${index + 1}. ${recommendation.slice(0, 95)}${recommendation.length > 95 ? '...' : ''}`, 55, y)
      y += 38
    })

    ctx.fillStyle = '#f0c879'
    ctx.font = '13px Arial'
    ctx.fillText(result.disclaimer || '', 55, 650)
    const link = document.createElement('a')
    link.download = 'hireshield-analysis.png'
    link.href = canvas.toDataURL('image/png')
    link.click()
  }

  return <div className="app">
    <aside className="sidebar">
      <div className="brand"><div className="brand-icon"><ShieldCheck size={23}/></div><div><b>HireShield</b><small>AI RISK SCREENING</small></div></div>
      <div className="nav-label">WORKSPACE</div>
      <button className={tab==='analyzer'?'nav active':'nav'} onClick={()=>setTab('analyzer')}><Search size={17}/> Message analyzer</button>
      <button className={tab==='guidance'?'nav active':'nav'} onClick={()=>setTab('guidance')}><FileText size={17}/> Safety guidance</button>
      <div className="side-bottom"><div className="secure"><LockKeyhole size={16}/><span><b>Privacy-first MVP</b><small>Text is not saved by this demo</small></span></div><small className="version">HACKATHON MVP · v1.0</small></div>
    </aside>
    <main className="main">
      <header><div><span className="eyebrow">RECRUITMENT CYBER SAFETY</span><h1>{tab==='analyzer'?'Job message analysis':'Safety guidance'}</h1><p>Understand warning signs before you respond to a job offer.</p></div><div className="header-pill"><span></span> Screening engine ready</div></header>
      {tab==='analyzer' ? <div className="layout">
        <section className="panel input-panel">
          <div className="panel-title"><div className="title-icon"><FileText size={18}/></div><div><h2>Analyze a job message</h2><p>Paste a job post, recruiter message or offer text.</p></div></div>
          <label>TEXT MESSAGE</label>
          <textarea value={text} onChange={e=>{setText(e.target.value);setUploadFile(null);setExtractedText('')}} placeholder="Paste the job offer or recruiter message here..."/>
          <div className="textarea-footer"><span>{text.length.toLocaleString()} / 12,000 characters</span><button className="text-btn" onClick={()=>{setText('');setResult(null);setError('')}}>Clear</button></div>
          <div className="samples"><b>TRY A SAMPLE</b>{samples.map(s=><button key={s.label} onClick={()=>{setText(s.text);setResult(null);setError('')}}>{s.label}<ArrowUpRight size={13}/></button>)}</div>
          <div className="file-import">
            <label htmlFor="file-upload"><Upload size={16}/><span><b>Or import a PDF or image</b><small>PDF, PNG, JPG, JPEG, WEBP, BMP or TIFF · max 10 MB</small></span></label>
            <input id="file-upload" type="file" accept=".pdf,.png,.jpg,.jpeg,.webp,.bmp,.tiff,image/*,application/pdf" onChange={e=>{setUploadFile(e.target.files?.[0] || null);setText('');setResult(null);setError('')}}/>
            {uploadFile && <div className="selected-file"><FileText size={14}/>{uploadFile.name}</div>}
          </div>
          {error && <div className="error"><AlertTriangle size={16}/>{error}</div>}
          <button className="analyze-btn" onClick={uploadFile ? analyzeFile : analyze} disabled={loading}>{loading?'Analyzing...':<><Search size={17}/> {uploadFile?'Analyze uploaded file':'Analyze message'}</>}</button>
          <p className="privacy-note"><LockKeyhole size={13}/> Demo mode: analysis runs locally on your backend; input is not persisted.</p>
        </section>
        <section className="panel result-panel">
          {!result ? <div className="empty"><div className="empty-icon"><Activity size={27}/></div><h2>Analysis results</h2><p>Your risk indicators and recommended next steps will appear here.</p><div className="empty-list"><span><ShieldCheck size={16}/> Explainable risk signals</span><span><AlertTriangle size={16}/> Evidence from the message</span><span><FileText size={16}/> Practical safety guidance</span></div></div> :
            <div className="results">
              <div className="result-heading"><div><span className="eyebrow">SCREENING SUMMARY</span><h2>Analysis complete</h2></div><span className={`risk-tag ${result.risk_level}`}>{result.risk_level==='high'?'High indicators':result.risk_level==='caution'?'Caution':'Low indicators'}</span></div>
              {result.source && <div className="source-summary">Imported {result.source.type}: {result.source.filename} · {result.source.extracted_characters} characters extracted</div>}
              {extractedText && <details className="extracted-text"><summary>View extracted text</summary><p>{extractedText}</p></details>}
              <div className="score-row"><div><small>HEURISTIC RISK SCORE</small><div className="score">{result.risk_score}<span>/100</span></div><p>{result.verdict}</p></div><div className={`score-ring ${result.risk_level}`}><ShieldCheck size={30}/></div></div>
              <div className="section-label">DETECTED SIGNALS <span>{result.signals.length}</span></div>
              {result.signals.length===0 ? <div className="no-signals">No configured rule matched this message. This does not prove the offer is legitimate.</div> : result.signals.map(s=><div className="signal" key={s.rule_id}><div className="signal-top"><b>{s.name}</b><span className={`severity ${s.severity}`}>{s.severity}</span></div><p>{s.explanation}</p><div className="evidence">{s.evidence.map((e,i)=><code key={i}>“{e}”</code>)}</div><small>{s.rule_id} · +{s.points} points</small></div>)}
              <div className="section-label">RECOMMENDED ACTIONS</div>
              <ul className="actions">{result.recommendations.map((r,i)=><li key={i}>{r}</li>)}</ul>
              <div className="disclaimer">{result.disclaimer}</div>
              <div className="model-note">Engine: {result.model_status} · {result.model_note}</div>
              <div className="export-actions">
                <button className="export-btn" onClick={exportPdf}><Download size={16}/> Download PDF report</button>
                <button className="export-btn image-export" onClick={exportImage}><Image size={16}/> Download image report</button>
              </div>
            </div>}
        </section>
      </div> : <section className="panel guidance">
        <span className="eyebrow">RESEARCH-INFORMED CHECKLIST</span><h2>Pause. Verify. Protect your information.</h2>
        <div className="guide-grid">
          <article><AlertTriangle/><h3>Never pay to get a job</h3><p>Be cautious of registration, processing, training, security-deposit or joining-kit payments requested as a condition of recruitment.</p><small>Research anchor: NCS fraud awareness</small></article>
          <article><LockKeyhole/><h3>Protect sensitive information</h3><p>Do not share OTPs, passwords, PINs, CVVs or sensitive financial information through unverified channels.</p><small>Research anchors: NCS + CERT-In</small></article>
          <article><Link2/><h3>Verify links and identities</h3><p>Check the employer's official website independently. Do not trust a link or contact detail simply because it appears in a message.</p><small>Research anchor: CERT-In CIAD-2026-0020</small></article>
          <article><Activity/><h3>Be alert to pressure tactics</h3><p>Pause when a message demands immediate payment, urgent action or sensitive information. Independently verify voice and video requests too.</p><small>Research anchor: CERT-In CIAD-2026-0020</small></article>
        </div>
        <div className="source-box"><b>Research sources</b><p>National Career Service — Jobseeker Fraud Awareness campaign.</p><p>CERT-In Advisory CIAD-2026-0020 — Defending Against Frontier AI Driven Cyber Risks (26 April 2026).</p><p className="muted">This application provides screening guidance only. It does not authenticate a recruiter, employer, URL, voice or video.</p></div>
      </section>}
      <footer>HireShield AI · Research-informed screening · Not a fraud determination</footer>
    </main>
  </div>
}

createRoot(document.getElementById('root')).render(<App/>)
