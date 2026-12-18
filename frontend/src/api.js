async function request(path, options = {}) {
  const res = await fetch(path, options)
  if (!res.ok) {
    let detail = `Erreur ${res.status}`
    try {
      const body = await res.json()
      if (body.detail) detail = typeof body.detail === 'string' ? body.detail : JSON.stringify(body.detail)
    } catch { /* réponse non JSON */ }
    throw new Error(detail)
  }
  return res.status === 204 ? null : res.json()
}

export const api = {
  listDocuments: () => request('/api/documents'),
  uploadDocument: (file) => {
    const form = new FormData()
    form.append('file', file)
    return request('/api/documents', { method: 'POST', body: form })
  },
  deleteDocument: (id) => request(`/api/documents/${id}`, { method: 'DELETE' }),
  ask: (question, documentIds) =>
    request('/api/ask', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ question, document_ids: documentIds?.length ? documentIds : null }),
    }),
  stats: () => request('/api/stats'),
}
