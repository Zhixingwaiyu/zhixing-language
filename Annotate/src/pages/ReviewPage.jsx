import { useEffect, useMemo, useState } from 'react'
import { api } from '../lib/api'
import { mapBookmark } from '../lib/formatters'
import { ActionButton, EmptyBlock, LoadingBlock, PageHeader, SectionCard } from '../components/ShellParts'

const modeLabels = {
  mixed: '混合模式',
  word: '单词模式',
  sentence: '句子模式'
}

export default function ReviewPage() {
  const [loading, setLoading] = useState(true)
  const [cards, setCards] = useState([])
  const [mode, setMode] = useState('mixed')
  const [currentIndex, setCurrentIndex] = useState(0)
  const [flipped, setFlipped] = useState(false)
  const [stats, setStats] = useState({ know: 0, fuzzy: 0, forget: 0 })

  useEffect(() => {
    Promise.all([
      api.listBookmarks({ itemType: 'word' }),
      api.listBookmarks({ itemType: 'sentence' })
    ])
      .then(([wordRes, sentenceRes]) => setCards([...(wordRes.items || []).map(mapBookmark), ...(sentenceRes.items || []).map(mapBookmark)]))
      .finally(() => setLoading(false))
  }, [])

  const queue = useMemo(() => mode === 'mixed' ? cards : cards.filter((card) => card.category === mode), [cards, mode])
  const currentCard = queue[currentIndex] || null
  const finished = queue.length > 0 && currentIndex >= queue.length

  function rate(action) {
    setStats((current) => ({ ...current, [action]: current[action] + 1 }))
    setFlipped(false)
    setCurrentIndex((value) => value + 1)
  }

  function restart(nextMode = mode) {
    setMode(nextMode)
    setCurrentIndex(0)
    setFlipped(false)
    setStats({ know: 0, fuzzy: 0, forget: 0 })
  }

  return (
    <div className="stack-page">
      <PageHeader eyebrow="复习" title="把语笺内容转成轻量的翻卡练习。" description="在词汇、句子和混合模式之间切换，用更短的节奏把记忆重新唤醒。" />
      <SectionCard>
        <div className="chip-row">
          {Object.entries(modeLabels).map(([key, label]) => (
            <button key={key} className={mode === key ? 'chip chip--active' : 'chip'} onClick={() => restart(key)} type="button">{label}</button>
          ))}
        </div>
      </SectionCard>

      <SectionCard className="review-card">
        {loading ? <LoadingBlock /> : queue.length === 0 ? <EmptyBlock title="还没有可复习的内容" hint="先在阅读页保存几个词，或在语笺里积累句子。" /> : finished ? (
          <div className="result-panel">
            <h3>本轮完成</h3>
            <div className="stat-row">
              <div><strong>{stats.know}</strong><span>认识</span></div>
              <div><strong>{stats.fuzzy}</strong><span>模糊</span></div>
              <div><strong>{stats.forget}</strong><span>不认识</span></div>
            </div>
            <ActionButton onClick={() => restart()}>重新开始</ActionButton>
          </div>
        ) : currentCard ? (
          <>
            <div className="progress-line"><span style={{ width: `${Math.round(currentIndex / queue.length * 100)}%` }} /></div>
            <button className={flipped ? 'flash-card flash-card--flipped' : 'flash-card'} onClick={() => setFlipped((value) => !value)} type="button">
              <div className="flash-card__face">
                <div className="eyebrow">{currentCard.category === 'word' ? '词汇' : '句子'}</div>
                <h3>{currentCard.title}</h3>
                <p>{flipped ? (currentCard.content || currentCard.sentence || '暂无补充内容') : '点一下翻面查看释义或上下文'}</p>
              </div>
            </button>
            <div className="inline-actions inline-actions--triple">
              <ActionButton tone="soft" onClick={() => rate('forget')} disabled={!flipped}>不认识</ActionButton>
              <ActionButton tone="soft" onClick={() => rate('fuzzy')} disabled={!flipped}>模糊</ActionButton>
              <ActionButton onClick={() => rate('know')} disabled={!flipped}>认识</ActionButton>
            </div>
          </>
        ) : null}
      </SectionCard>
    </div>
  )
}