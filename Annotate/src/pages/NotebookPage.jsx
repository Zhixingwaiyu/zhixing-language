import { useEffect, useMemo, useState } from 'react'
import { Trash } from '@phosphor-icons/react'
import { api } from '../lib/api'
import { mapBookmark } from '../lib/formatters'
import { ActionButton, EmptyBlock, LoadingBlock, PageHeader, SearchInput, SectionCard } from '../components/ShellParts'
import MarkdownRenderer from '../components/MarkdownRenderer'

export default function NotebookPage() {
  const [items, setItems] = useState([])
  const [loading, setLoading] = useState(true)
  const [category, setCategory] = useState('word')
  const [query, setQuery] = useState('')
  const [editingId, setEditingId] = useState(null)
  const [draftNote, setDraftNote] = useState('')

  useEffect(() => {
    Promise.all([
      api.listBookmarks({ itemType: 'word' }),
      api.listBookmarks({ itemType: 'sentence' })
    ])
      .then(([wordRes, sentenceRes]) => setItems([...(wordRes.items || []).map(mapBookmark), ...(sentenceRes.items || []).map(mapBookmark)]))
      .finally(() => setLoading(false))
  }, [])

  const filtered = useMemo(() => items
    .filter((item) => item.category === category)
    .filter((item) => `${item.title} ${item.content} ${item.sentence} ${item.tags.join(' ')}`.toLowerCase().includes(query.trim().toLowerCase())), [category, items, query])

  async function removeItem(id) {
    await api.deleteBookmark(id)
    setItems((current) => current.filter((item) => item.id !== id))
  }

  async function saveNote(id) {
    const result = await api.updateBookmarkNote(id, { note: draftNote })
    setItems((current) => current.map((item) => item.id === id ? { ...item, note: result.note || draftNote, content: result.analysis || result.note || item.content } : item))
    setEditingId(null)
    setDraftNote('')
  }

  return (
    <div className="stack-page">
      <PageHeader eyebrow="语笺" title="把阅读中积累下来的词和句，整理成可编辑的卡片。" description="把重点词汇、例句和补充笔记收在一起，随时回看、整理和追加理解。" />
      <SectionCard>
        <div className="chip-row">
          <button className={category === 'word' ? 'chip chip--active' : 'chip'} onClick={() => setCategory('word')} type="button">生词</button>
          <button className={category === 'sentence' ? 'chip chip--active' : 'chip'} onClick={() => setCategory('sentence')} type="button">收藏句</button>
        </div>
        <SearchInput value={query} onChange={setQuery} placeholder="搜索语笺内容" />
      </SectionCard>

      <SectionCard>
        {loading ? <LoadingBlock /> : filtered.length === 0 ? <EmptyBlock title="还没有对应语笺内容" hint="在阅读页点保存到语笺后，这里会自动同步。" /> : (
          <div className="list-stack">
            {filtered.map((item) => (
              <article key={item.id} className="note-card">
                <div className="note-card__top">
                  <div>
                    <div className="doc-card__title">{item.title}</div>
                    <div className="doc-card__meta">{item.source} · {item.savedAt}</div>
                  </div>
                  <button className="icon-button" onClick={() => removeItem(item.id)} type="button"><Trash size={18} /></button>
                </div>
                <div className="tag-row">{item.tags.map((tag) => <span key={tag} className="tag">{tag}</span>)}</div>
                <MarkdownRenderer content={item.content || item.sentence || '暂无补充说明'} className="note-card__content" />
                {editingId === item.id ? (
                  <div className="detail-stack">
                    <label className="field">
                      <span>补充笔记</span>
                      <div className="field__control field__control--textarea">
                        <textarea rows="4" value={draftNote} onChange={(event) => setDraftNote(event.target.value)} />
                      </div>
                    </label>
                    <ActionButton onClick={() => saveNote(item.id)}>保存笔记</ActionButton>
                  </div>
                ) : (
                  <ActionButton tone="soft" onClick={() => { setEditingId(item.id); setDraftNote(item.note || item.content || '') }}>编辑笔记</ActionButton>
                )}
              </article>
            ))}
          </div>
        )}
      </SectionCard>
    </div>
  )
}