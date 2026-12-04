import { useEffect, useMemo, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { api } from '../lib/api'
import { mapDoc } from '../lib/formatters'
 

const filters = ['全部', '最近', '西语', '法语', '英语']

export default function LibraryPage() {
  const navigate = useNavigate()
  const [docs, setDocs] = useState([])
  const [loading, setLoading] = useState(true)
  const [query, setQuery] = useState('')
  const [activeFilter, setActiveFilter] = useState('全部')
  const [actionDoc, setActionDoc] = useState(null)

  useEffect(() => {
    api.listDocs()
      .then((list) => setDocs((list || []).map(mapDoc).sort((left, right) => right.createTime - left.createTime)))
      .finally(() => setLoading(false))
  }, [])

  const filteredDocs = useMemo(() => {
    let result = docs
    if (activeFilter === '最近') {
      result = docs.slice(0, 3)
    } else if (activeFilter !== '全部') {
      result = docs.filter((item) => item.language === activeFilter)
    }
    if (query.trim()) {
      const key = query.trim().toLowerCase()
      result = result.filter((item) => `${item.title} ${item.language}`.toLowerCase().includes(key))
    }
    return result
  }, [activeFilter, docs, query])

  async function handleRename(doc) {
    const newTitle = window.prompt('修改材料名称', doc.title)
    if (newTitle && newTitle.trim() && newTitle.trim() !== doc.title) {
      try {
        await api.renameDoc(doc.id, newTitle.trim())
        setDocs(docs.map(d => d.id === doc.id ? { ...d, title: newTitle.trim() } : d))
      } catch(e) {
        alert(e.message || '重命名失败')
      }
    }
    setActionDoc(null)
  }

  async function handleDelete(doc) {
    if (window.confirm(`确定要删除 "\${doc.title}" 吗？`)) {
      try {
        await api.deleteDoc(doc.id)
        setDocs(docs.filter(d => d.id !== doc.id))
      } catch(e) {
        alert(e.message || '删除失败')
      }
    }
    setActionDoc(null)
  }

  function openActionSheet(e, doc) {
    e.stopPropagation();
    e.preventDefault();
    setActionDoc(doc);
  }

  function getThumbType(sourceType) {
    if (sourceType === 'image') {
      return 'image'
    }
    if (sourceType === 'pdf' || sourceType === 'text') {
      return 'doc'
    }
    return 'stack'
  }

  return (
    <div className="library-page">
      <div className="library-top">
        <div className="library-nav">
          <button className="nav-btn-web" onClick={() => navigate('/home')} type="button" aria-label="返回首页">
            <span className="nav-icon-web">‹</span>
          </button>
          <div className="library-nav-title">学习库</div>
          <button className="nav-btn-web" type="button" aria-label="更多操作">
            <span className="nav-icon-web nav-icon-web--more">···</span>
          </button>
        </div>

        <div className="library-search-wrap">
          <span className="library-search-icon">⌕</span>
          <input
            className="library-search-input"
            value={query}
            onChange={(event) => setQuery(event.target.value)}
            placeholder="搜索材料"
          />
        </div>

        <div className="library-filter-scroll">
          <div className="library-filter-row">
            {filters.map((item) => (
              <button
                key={item}
                className={activeFilter === item ? 'library-filter-pill library-filter-pill--active' : 'library-filter-pill'}
                onClick={() => setActiveFilter(item)}
                type="button"
              >
                <span className="library-filter-text">{item}</span>
              </button>
            ))}
          </div>
        </div>
      </div>

      <div className="library-list">
        {loading ? (
          <div className="library-skeleton-wrap">
            {[1, 2, 3].map((item) => (
              <div className="library-skeleton-card" key={item}>
                <div className="library-skeleton-thumb" />
                <div className="library-skeleton-main">
                  <div className="library-skeleton-line library-skeleton-line-lg" />
                  <div className="library-skeleton-line library-skeleton-line-md" />
                  <div className="library-skeleton-line library-skeleton-line-sm" />
                </div>
              </div>
            ))}
          </div>
        ) : filteredDocs.length ? (
          filteredDocs.map((doc) => {
            const progressPercent = Math.min(100, Math.max(8, doc.progressPercent || 0))
            const thumbType = getThumbType(doc.sourceType)

            return (
              <button
                key={doc.id}
                className="library-doc-card"
                onClick={() => navigate(`/reader/${doc.id}`, { state: { title: doc.title } })}
                type="button"
              >
                <div className="library-thumb">
                  {thumbType === 'image' ? (
                    <div className="library-thumb-image">
                      <span className="mountain mountain-1" />
                      <span className="mountain mountain-2" />
                      <span className="sun-dot" />
                    </div>
                  ) : thumbType === 'doc' ? (
                    <div className="library-thumb-doc">
                      <span className="library-doc-line" />
                      <span className="library-doc-line" />
                      <span className="library-doc-line library-doc-line--short" />
                    </div>
                  ) : (
                    <div className="library-thumb-stack">
                      <span className="stack-box stack-box-1" />
                      <span className="stack-box stack-box-2" />
                    </div>
                  )}
                </div>

                <div className="library-doc-main">
                  <div className="library-row-top">
                    <div className="library-title-stack">
                      <span className="library-doc-title">{doc.title}</span>
                    </div>
                    <button className="library-more-btn" onClick={(e) => openActionSheet(e, doc)} type="button">···</button>
                  </div>

                  <div className="library-meta-top-row">
                    <span className="library-type-tag">{doc.language}</span>
                    <span className="library-meta-right">0/{doc.pageCount}页 {progressPercent}%</span>
                  </div>

                  <div className="library-meta-row">
                    <span className="library-meta-left">{doc.pageCount}页，最近学习 {doc.updatedAt}</span>
                    <span className="library-meta-right library-meta-right--secondary">{String(doc.sourceType).toUpperCase()}</span>
                  </div>

                  <div className="library-progress-track">
                    <div className="library-progress-fill" style={{ width: `${progressPercent}%` }} />
                  </div>
                </div>
              </button>
            )
          })
        ) : (
          <div className="library-empty-state">
            <div className="library-empty-illustration" />
            <div className="library-empty-title">还没有学习材料</div>
            <div className="library-empty-text">先从首页导入一份学习材料吧。</div>
          </div>
        )}
      </div>
    </div>
  )
}