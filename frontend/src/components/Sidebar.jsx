import { useRef, useState } from 'react'
import { api } from '../api'

const formatSize = (b) => (b > 1e6 ? `${(b / 1e6).toFixed(1)} Mo` : `${Math.ceil(b / 1e3)} Ko`)

export default function Sidebar({ documents, selected, setSelected, stats, onChange, onError }) {
  const [uploading, setUploading] = useState('')
  const [dragging, setDragging] = useState(false)
  const input = useRef(null)

  const upload = async (files) => {
    for (const file of files) {
      setUploading(file.name)
      try {
        await api.uploadDocument(file)
      } catch (e) {
        onError(`${file.name} : ${e.message}`)
      }
    }
    setUploading('')
    onChange()
  }

  const remove = async (doc) => {
    if (!confirm(`Supprimer « ${doc.filename} » et tous ses passages indexés ?`)) return
    await api.deleteDocument(doc.id)
    onChange()
  }

  const toggle = (id) =>
    setSelected((s) => (s.includes(id) ? s.filter((x) => x !== id) : [...s, id]))

  return (
    <aside className="sidebar">
      <div className="brand">
        <div className="logo">◆</div>
        <div>
          <h1>FjordAI</h1>
          <p className="muted">Assistant documentaire intelligent</p>
        </div>
      </div>

      <div
        className={`dropzone ${dragging ? 'dragging' : ''}`}
        onClick={() => input.current.click()}
        onDragOver={(e) => { e.preventDefault(); setDragging(true) }}
        onDragLeave={() => setDragging(false)}
        onDrop={(e) => { e.preventDefault(); setDragging(false); upload([...e.dataTransfer.files]) }}
      >
        <input
          ref={input}
          type="file"
          multiple
          accept=".pdf,.docx,.txt,.md"
          hidden
          onChange={(e) => { upload([...e.target.files]); e.target.value = '' }}
        />
        {uploading ? (
          <><span className="spinner" /> Indexation de {uploading}…</>
        ) : (
          <>
            <strong>Déposer des documents</strong>
            <span className="muted">PDF, Word, TXT, Markdown</span>
          </>
        )}
      </div>

      <div className="section-title">
        Documents ({documents.length})
        {selected.length > 0 && (
          <button className="link" onClick={() => setSelected([])}>Tout inclure</button>
        )}
      </div>
      <p className="hint">
        {selected.length
          ? `Recherche limitée à ${selected.length} document(s)`
          : 'Recherche dans tous les documents. Cochez pour filtrer.'}
      </p>

      <ul className="doclist">
        {documents.map((d) => (
          <li key={d.id} className={selected.includes(d.id) ? 'active' : ''}>
            <label>
              <input type="checkbox" checked={selected.includes(d.id)} onChange={() => toggle(d.id)} />
              <span className="docname" title={d.filename}>{d.filename}</span>
            </label>
            <div className="docmeta">
              {d.n_pages} p. · {d.n_chunks} passages · {formatSize(d.size_bytes)}
              <button className="icon" title="Supprimer" onClick={() => remove(d)}>✕</button>
            </div>
          </li>
        ))}
        {documents.length === 0 && <li className="empty">Aucun document pour l'instant.</li>}
      </ul>

      {stats && (
        <div className="stats">
          <div><strong>{stats.chunks}</strong><span>passages</span></div>
          <div><strong>{stats.questions}</strong><span>questions</span></div>
          <div><strong>{(stats.avg_latency_ms / 1000).toFixed(1)} s</strong><span>temps moyen</span></div>
        </div>
      )}
    </aside>
  )
}
