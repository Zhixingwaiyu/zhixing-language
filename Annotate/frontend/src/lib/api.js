import { clearTokens, getAccessToken, getRefreshToken, saveTokens } from './storage'

const baseURL = import.meta.env.VITE_API_BASE_URL || ''

let refreshingPromise = null

async function refreshAccessToken() {
  if (!getRefreshToken()) {
    throw new Error('登录已过期，请重新登录')
  }

  if (!refreshingPromise) {
    refreshingPromise = fetch(`${baseURL}/api/auth/refresh`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        Authorization: `Bearer ${getRefreshToken()}`
      }
    })
      .then(async (response) => {
        const payload = await response.json().catch(() => ({}))
        if (!response.ok) {
          throw new Error(payload.error || '刷新登录状态失败')
        }
        saveTokens(payload.access_token, null)
        return payload.access_token
      })
      .finally(() => {
        refreshingPromise = null
      })
  }

  return refreshingPromise
}

async function request(path, options = {}, retry = true) {
  const headers = new Headers(options.headers || {})
  const token = getAccessToken()

  if (token) {
    headers.set('Authorization', `Bearer ${token}`)
  }

  const response = await fetch(`${baseURL}${path}`, {
    ...options,
    headers
  })

  if (response.status === 401 && retry && getRefreshToken()) {
    try {
      await refreshAccessToken()
      return request(path, options, false)
    } catch {
      clearTokens()
      throw new Error('登录已过期，请重新登录')
    }
  }

  const contentType = response.headers.get('content-type') || ''
  const payload = contentType.includes('application/json') ? await response.json() : await response.text()

  if (!response.ok) {
    const message = typeof payload === 'string'
      ? payload
      : payload.error || payload.detail || `HTTP ${response.status}`
    throw new Error(message)
  }

  return payload
}

function buildQuery(params) {
  const search = new URLSearchParams()
  Object.entries(params).forEach(([key, value]) => {
    if (value !== undefined && value !== null && value !== '') {
      search.set(key, String(value))
    }
  })
  const query = search.toString()
  return query ? `?${query}` : ''
}

export const api = {
  async register(payload) {
    return request('/api/auth/register', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        username: payload.username,
        email: payload.email,
        password: payload.password
      })
    })
  },
  async login(payload) {
    const result = await request('/api/auth/login', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        username_or_email: payload.usernameOrEmail,
        password: payload.password
      })
    })
    saveTokens(result.access_token, result.refresh_token)
    return result
  },
  async refresh() {
    const accessToken = await refreshAccessToken()
    return { access_token: accessToken }
  },
  async getMe() {
    return request('/api/auth/me')
  },
  async logout() {
    try {
      await request('/api/auth/logout', { method: 'POST' })
    } finally {
      clearTokens()
    }
  },
  async upload(payload) {
    if (payload.file) {
      const form = new FormData()
      form.append('file', payload.file)
      form.append('target_language', payload.targetLanguage || 'Spanish')
      form.append('level', payload.level || 'beginner')
      form.append('purpose', payload.purpose || '')
      form.append('title', payload.title || 'Untitled')
      return request('/api/upload', {
        method: 'POST',
        body: form
      })
    }

    const form = new URLSearchParams()
    form.set('raw_text', payload.rawText || '')
    form.set('url', payload.url || '')
    form.set('target_language', payload.targetLanguage || 'Spanish')
    form.set('level', payload.level || 'beginner')
    form.set('purpose', payload.purpose || '')
    form.set('title', payload.title || 'Untitled')

    return request('/api/upload', {
      method: 'POST',
      headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
      body: form.toString()
    })
  },
  listDocs() {
    return request('/api/list')
  },
  getDoc(docId) {
    return request(`/api/query/${docId}`)
  },
  wordLookup(payload) {
    return request('/api/word/lookup', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        token_id: payload.tokenId,
        doc_id: payload.docId,
        language: payload.language || 'spanish'
      })
    })
  },
  wordDeep(payload) {
    return request('/api/word/deep', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        token_id: payload.tokenId,
        doc_id: payload.docId,
        language: payload.language || 'spanish'
      })
    })
  },
  chatSendSync(payload) {
    return request('/api/chat/send/sync', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        session_id: payload.sessionId || '',
        message: payload.message,
        language: payload.language || 'en',
        doc_context: payload.docContext || ''
      })
    })
  },
  chatAnalyzeSync(payload) {
    return request('/api/chat/analyze/sync', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        selected: payload.selected,
        language: payload.language,
        sentence: payload.sentence || '',
        paragraph: payload.paragraph || '',
        type: 'auto'
      })
    })
  },
  addBookmark(payload) {
    return request('/api/chat/bookmark', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        content: payload.content,
        item_type: payload.itemType || 'word',
        sentence: payload.sentence || '',
        paragraph: payload.paragraph || '',
        language: payload.language || 'en',
        doc_id: payload.docId || null,
        note: payload.note || ''
      })
    })
  },
  listBookmarks(payload = {}) {
    return request(`/api/chat/bookmark${buildQuery({
      page: payload.page || 1,
      per_page: payload.perPage || 50,
      language: payload.language,
      item_type: payload.itemType,
      content: payload.content
    })}`)
  },
  deleteBookmark(id) {
    return request(`/api/chat/bookmark/${id}`, { method: 'DELETE' })
  },
  updateBookmarkNote(id, payload) {
    return request(`/api/chat/bookmark/${id}/note`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        note: payload.note,
        analysis: payload.analysis
      })
    })
  }
,
  deleteDoc(docId) {
    return request(`/api/delete/${docId}`, { method: 'DELETE' })
  },
  renameDoc(docId, title) {
    return request(`/api/rename/${docId}`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ title })
    })
  }
}