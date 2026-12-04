import { useEffect, useRef, useState } from 'react'
import { useLocation, useNavigate } from 'react-router-dom'
import { DotsThree, MagnifyingGlass, UploadSimple, Robot, CaretRight } from '@phosphor-icons/react'
import logoImage from '../../logo-mark.png'
import { api } from '../lib/api'
import { mapDoc } from '../lib/formatters'
import { useApp } from '../context/AppContext'
import { Spinner } from '../components/Loader'

function languageFromProfile(profile) {
  return profile?.lang || 'Spanish'
}

export default function HomePage() {
  const navigate = useNavigate()
  const location = useLocation()
  const { guestMode, onboardingProfile, user } = useApp()
  const fileInputRef = useRef(null)
  const uploadPanelRef = useRef(null)
  const [docs, setDocs] = useState([])
  const [stats, setStats] = useState({ words: 0, sentences: 0 })
  const [loading, setLoading] = useState(true)
  const [uploadMode, setUploadMode] = useState('text')
  const [uploadForm, setUploadForm] = useState({ title: '', rawText: '', url: '' })
  const [submitting, setSubmitting] = useState(false)
  const [message, setMessage] = useState('')
  const [showTip, setShowTip] = useState(true)

  useEffect(() => {
    if (guestMode) {
      setDocs([])
      setStats({ words: 18, sentences: 6 })
      setMessage('当前是访客模式，可先浏览界面；登录后再同步真实材料与学习记录。')
      setLoading(false)
      return
    }

    Promise.all([
      api.listDocs(),
      api.listBookmarks({ itemType: 'word' }),
      api.listBookmarks({ itemType: 'sentence' })
    ])
      .then(([docList, wordRes, sentenceRes]) => {
        const mapped = (docList || []).map(mapDoc).sort((left, right) => right.createTime - left.createTime)
        setDocs(mapped)
        setStats({
          words: wordRes.total || (wordRes.items || []).length,
          sentences: sentenceRes.total || (sentenceRes.items || []).length
        })
      })
      .catch(() => {
        setMessage('当前还没有拉到在线数据，可以先浏览页面结构。')
      })
      .finally(() => setLoading(false))
  }, [guestMode])

  useEffect(() => {
    if (!location.state?.openUpload) {
      return
    }

    if (location.state.uploadMode === 'text' || location.state.uploadMode === 'url') {
      setUploadMode(location.state.uploadMode)
    }

    if (location.state.notice) {
      setMessage(location.state.notice)
    }

    uploadPanelRef.current?.scrollIntoView({ behavior: 'smooth', block: 'start' })
    navigate(location.pathname, { replace: true, state: null })
  }, [location.pathname, location.state, navigate])

  async function submitUpload(payload) {
    if (guestMode) {
      setMessage('访客模式下不上传真实材料，先体验布局与交互；登录后即可正常解析。')
      return
    }
    try {
      setSubmitting(true)
      setMessage('')
      const result = await api.upload({
        ...payload,
        targetLanguage: languageFromProfile(onboardingProfile),
        level: onboardingProfile?.level || 'beginner',
        purpose: onboardingProfile?.purpose || ''
      })
      setMessage('上传完成，已为你跳到阅读页。')
      navigate(`/reader/${result.id}`, { state: { title: payload.title || 'Untitled' } })
    } catch (error) {
      setMessage(error.message || '上传失败')
    } finally {
      setSubmitting(false)
    }
  }

  function handleFileChange(event) {
    const file = event.target.files?.[0]
    if (!file) {
      return
    }
    submitUpload({ file, title: file.name })
    event.target.value = ''
  }

  function submitCurrentMode() {
    if (uploadMode === 'text') {
      submitUpload({ rawText: uploadForm.rawText, title: uploadForm.title || '文本材料' })
      return
    }
    submitUpload({ url: uploadForm.url, title: uploadForm.title || uploadForm.url || '网页材料' })
  }

  return (
    <div className="home-page">
      <input ref={fileInputRef} className="hidden-input" type="file" accept=".pdf,.txt,.md,.csv,.jpg,.jpeg,.png" onChange={handleFileChange} />

      <div className="home-header">
        <div className="home-header__inner">
          <div className="brand-row">
            <img className="brand-logo" src={logoImage} alt="语笺" />
            <div>
              <div className="greeting">Buenos dias</div>
              <div className="subline">今天继续你的西语学习</div>
            </div>
          </div>
          <button className="avatar-btn" onClick={() => navigate('/profile')} type="button">
            <DotsThree size={20} weight="bold" />
          </button>
        </div>

        <label className="search-wrap home-search-wrap">
          <MagnifyingGlass size={16} color="#9dbbd0" />
          <input className="s-input" placeholder="查单词、句子" />
        </label>

        {showTip ? (
          <div className="tip-banner">
            <div className="tip-text">第一次使用？先上传一份材料，点词后即可获得 AI 释义与复习建议</div>
            <button className="tip-close" onClick={() => setShowTip(false)} type="button">×</button>
          </div>
        ) : null}
      </div>

      <div className="action-row action-row--home">
        <button className="action-btn action-btn-primary" onClick={() => fileInputRef.current?.click()} type="button">
          <UploadSimple size={28} color="#4BA8D8" />
          <span className="action-label">文件上传</span>
          <span className="action-subtitle">OCR / 导入 PDF</span>
        </button>
        <button className="action-btn action-btn-secondary" onClick={() => navigate('/reader?mode=chat')} type="button">
          <Robot size={28} color="#1E8AAE" />
          <span className="action-label">AI 智能体</span>
          <span className="action-subtitle">问语法 / 练表达</span>
        </button>
      </div>

      <div className="section section-recent-web">
        <div className="section-hd">
          <span className="section-title">最近材料</span>
          <button className="more-btn" onClick={() => navigate('/library')} type="button">
            <CaretRight size={18} color="#4BA8D8" />
          </button>
        </div>

        {!loading && docs.length > 0 ? (
          <>
            <button className="featured-card" onClick={() => navigate(`/reader/${docs[0].id}`, { state: { title: docs[0].title } })} type="button">
              <div className="featured-thumb">
                <div className="doc-thumb-line" />
                <div className="doc-thumb-line" />
                <div className="doc-thumb-line short" />
              </div>
              <div className="featured-main">
                <span className="featured-title">{docs[0].title}</span>
                <span className="featured-meta">{docs[0].language} | {docs[0].pageCount} 页 | 最近学习 {docs[0].updatedAt}</span>
                <div className="featured-progress-row">
                  <span className="featured-progress-text">0 / {docs[0].pageCount} 页</span>
                  <span className="featured-progress-text">0%</span>
                </div>
                <div className="featured-progress"><div className="featured-progress-fill" style={{ width: '0%' }} /></div>
              </div>
            </button>

            {docs.length > 1 ? (
              <div className="card">
                {docs.slice(1, 4).map((doc, index, list) => (
                  <button key={doc.id} className={index < list.length - 1 ? 'doc-row doc-row-sep' : 'doc-row'} onClick={() => navigate(`/reader/${doc.id}`, { state: { title: doc.title } })} type="button">
                    <div className="doc-file-icon">
                      <div className="dfi-line" />
                      <div className="dfi-line" />
                      <div className="dfi-line short" />
                    </div>
                    <div className="doc-info">
                      <span className="doc-title">{doc.title}</span>
                      <span className="doc-meta">{doc.language} | {doc.pageCount} 页 | {doc.updatedAt}</span>
                    </div>
                    <span className="doc-arr">›</span>
                  </button>
                ))}
              </div>
            ) : null}
          </>
        ) : (
          <div className="empty-state">
            <span className="empty-title">还没有学习材料</span>
            <span className="empty-subtitle">先导入一份 PDF 或上传学习材料</span>
            <button className="empty-btn" onClick={() => {
              if (guestMode) {
                setMessage('访客模式下不上传真实材料，先体验布局与交互；登录后即可正常解析。')
                return
              }
              fileInputRef.current?.click()
            }} type="button">
              <span className="empty-btn-text">立即上传</span>
            </button>
          </div>
        )}

        {message ? <div className={guestMode ? 'home-message-card home-message-card--muted' : 'home-message-card'}>{message}</div> : null}

        <div className="home-upload-panel" ref={uploadPanelRef}>
          <div className="home-upload-card">
            <div className="home-upload-head">
              <div>
                <div className="home-upload-title">导入新材料</div>
                <div className="home-upload-subtitle">支持粘贴文本、导入网页，或直接选择本地文件</div>
              </div>
              <button className="home-upload-file-btn" onClick={() => fileInputRef.current?.click()} type="button">选择文件</button>
            </div>

            <div className="home-upload-tabs">
              <button className={uploadMode === 'text' ? 'home-upload-tab home-upload-tab--active' : 'home-upload-tab'} onClick={() => setUploadMode('text')} type="button">粘贴文本</button>
              <button className={uploadMode === 'url' ? 'home-upload-tab home-upload-tab--active' : 'home-upload-tab'} onClick={() => setUploadMode('url')} type="button">网页链接</button>
            </div>

            <label className="home-upload-field">
              <span className="home-upload-label">材料标题</span>
              <input className="home-upload-input" value={uploadForm.title} onChange={(event) => setUploadForm((current) => ({ ...current, title: event.target.value }))} placeholder="例如：今日法语新闻" />
            </label>
          {uploadMode === 'text' ? (
            <label className="home-upload-field">
              <span className="home-upload-label">文章内容</span>
              <textarea className="home-upload-textarea" value={uploadForm.rawText} onChange={(event) => setUploadForm((current) => ({ ...current, rawText: event.target.value }))} rows="5" placeholder="把需要学习的文本直接粘贴到这里" />
            </label>
          ) : (
            <label className="home-upload-field">
              <span className="home-upload-label">网页地址</span>
              <input className="home-upload-input" value={uploadForm.url} onChange={(event) => setUploadForm((current) => ({ ...current, url: event.target.value }))} placeholder="https://example.com/article" />
            </label>
          )}

            <button className={submitting || (uploadMode === 'text' ? !uploadForm.rawText.trim() : !uploadForm.url.trim()) ? 'btn-start btn-start-disabled' : 'btn-start'} onClick={submitCurrentMode} type="button" disabled={submitting || (uploadMode === 'text' ? !uploadForm.rawText.trim() : !uploadForm.url.trim())}>
              <span className="btn-loading-wrapper">{submitting ? <><Spinner size={16} /> 上传中…</> : '开始解析'}</span>
            </button>
          </div>
        </div>
      </div>
    </div>
  )
}