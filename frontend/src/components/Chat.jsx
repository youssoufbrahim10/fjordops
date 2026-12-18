import { useEffect, useRef, useState } from 'react'
import { api } from '../api'

const SUGGESTIONS = [
  'Quelles sont les étapes de cette procédure ?',
  'Quels équipements de protection sont obligatoires ?',
  'Résume ce document en 5 points.',
]

// Transforme [1], [2] dans la réponse en pastilles cliquables
function Answer({ text, onCite }) {
  const parts = text.split(/(\[\d+\])/g)
  return (
    <div className="answer">
      {parts.map((p, i) => {
        const m = p.match(/^\[(\d+)\]$/)
        return m ? (
          <button key={i} className="cite" onClick={() => onCite(Number(m[1]))}>{m[1]}</button>
        ) : (
          <span key={i}>{p}</span>
        )
      })}
    </div>
  )
}

function Sources({ sources, open, setOpen }) {
  if (!sources?.length) return null
  return (
    <div className="sources">
      {sources.map((s) => (
        <div key={s.number} className={`source ${open === s.number ? 'open' : ''}`}>
          <button className="source-head" onClick={() => setOpen(open === s.number ? null : s.number)}>
            <span className="badge">{s.number}</span>
            <span className="docname">{s.filename}</span>
            <span className="muted">p. {s.page} · pertinence {Math.round(s.score * 100)} %</span>
          </button>
          {open === s.number && <p className="excerpt">{s.excerpt}…</p>}
        </div>
      ))}
    </div>
  )
}

function Message({ msg }) {
  const [open, setOpen] = useState(null)
  if (msg.role === 'user') return <div className="msg user">{msg.text}</div>
  return (
    <div className="msg bot">
      <Answer text={msg.text} onCite={setOpen} />
      <Sources sources={msg.sources} open={open} setOpen={setOpen} />
      {msg.latency_ms != null && <div className="latency">{(msg.latency_ms / 1000).toFixed(1)} s</div>}
    </div>
  )
}

export default function Chat({ selected, documents, onAnswered, onError }) {
  const [messages, setMessages] = useState([])
  const [question, setQuestion] = useState('')
  const [loading, setLoading] = useState(false)
  const bottom = useRef(null)

  useEffect(() => { bottom.current?.scrollIntoView({ behavior: 'smooth' }) }, [messages, loading])

  const send = async (q = question) => {
    q = q.trim()
    if (q.length < 3 || loading) return
    setQuestion('')
    setMessages((m) => [...m, { role: 'user', text: q }])
    setLoading(true)
    try {
      const res = await api.ask(q, selected)
      setMessages((m) => [...m, { role: 'bot', text: res.answer, sources: res.sources, latency_ms: res.latency_ms }])
      onAnswered()
    } catch (e) {
      onError(e.message)
      setMessages((m) => [...m, { role: 'bot', text: `⚠️ ${e.message}` }])
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="chat">
      <div className="messages">
        {messages.length === 0 && (
          <div className="welcome">
            <h2>Posez une question à vos documents</h2>
            <p className="muted">
              Les réponses sont générées uniquement à partir de vos fichiers, avec les sources citées.
            </p>
            {documents.length > 0 && (
              <div className="suggestions">
                {SUGGESTIONS.map((s) => <button key={s} onClick={() => send(s)}>{s}</button>)}
              </div>
            )}
          </div>
        )}
        {messages.map((m, i) => <Message key={i} msg={m} />)}
        {loading && <div className="msg bot"><span className="spinner" /> Recherche dans les documents…</div>}
        <div ref={bottom} />
      </div>

      <form className="composer" onSubmit={(e) => { e.preventDefault(); send() }}>
        <textarea
          value={question}
          placeholder={documents.length ? 'Ex. : Quelle est la procédure de cadenassage ?' : "Ajoutez d'abord un document à gauche"}
          rows={1}
          onChange={(e) => setQuestion(e.target.value)}
          onKeyDown={(e) => { if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); send() } }}
        />
        <button type="submit" disabled={loading || question.trim().length < 3}>Envoyer</button>
      </form>
    </div>
  )
}
