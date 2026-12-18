import { useEffect, useState } from 'react'
import { api } from './api'
import Sidebar from './components/Sidebar.jsx'
import Chat from './components/Chat.jsx'

export default function App() {
  const [documents, setDocuments] = useState([])
  const [selected, setSelected] = useState([])
  const [stats, setStats] = useState(null)
  const [error, setError] = useState('')

  const refresh = async () => {
    try {
      const [docs, s] = await Promise.all([api.listDocuments(), api.stats()])
      setDocuments(docs)
      setStats(s)
      setSelected((sel) => sel.filter((id) => docs.some((d) => d.id === id)))
    } catch (e) {
      setError(`Impossible de joindre l'API : ${e.message}`)
    }
  }

  useEffect(() => { refresh() }, [])

  return (
    <div className="layout">
      <Sidebar
        documents={documents}
        selected={selected}
        setSelected={setSelected}
        stats={stats}
        onChange={refresh}
        onError={setError}
      />
      <main className="main">
        {error && (
          <div className="banner" onClick={() => setError('')}>
            {error} <span className="muted">(cliquer pour fermer)</span>
          </div>
        )}
        <Chat selected={selected} documents={documents} onAnswered={refresh} onError={setError} />
      </main>
    </div>
  )
}
