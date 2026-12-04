import { useEffect, useMemo, useState, useRef } from 'react'
import { useLocation, useNavigate, useParams } from 'react-router-dom'
import { ArrowLeft, BookOpen, ChatCircleText, FloppyDisk, SpeakerHigh, Sparkle, PaperPlaneRight, CircleNotch } from '@phosphor-icons/react'
import { api } from '../lib/api'
import { languageCodeMap } from '../lib/formatters'
import { ActionButton, LoadingBlock, PageHeader, SectionCard } from '../components/ShellParts'
import MarkdownRenderer from '../components/MarkdownRenderer'
import { useApp } from '../context/AppContext'

function flattenConjugations(conjugations) {
  if (!conjugations) {
    return []
  }
  return Object.entries(conjugations).map(([pronoun, form]) => ({ pronoun, form }))
}

export default function ReaderPage() {
  const navigate = useNavigate()
  const { docId } = useParams()
  const location = useLocation()
  const { onboardingProfile } = useApp()
  const mode = new URLSearchParams(location.search).get('mode')
  const chatOnlyMode = mode === 'chat' && !docId
  const [doc, setDoc] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [selectedToken, setSelectedToken] = useState(null)
  const [selectedData, setSelectedData] = useState(null)
  const [wordLoading, setWordLoading] = useState(false)
  const [activeTab, setActiveTab] = useState(chatOnlyMode ? 'chat' : 'word')
  const [noteInput, setNoteInput] = useState('')
  const [noteId, setNoteId] = useState(null)
  const [saveNoteLoading, setSaveNoteLoading] = useState(false)
  const [noteSaved, setNoteSaved] = useState(false)
  const [fetchNoteLoading, setFetchNoteLoading] = useState(false)
  const [deepAnalysis, setDeepAnalysis] = useState('')
  const [deepLoading, setDeepLoading] = useState(false)
  const [chatInput, setChatInput] = useState('')
  const [chatMessages, setChatMessages] = useState([])
  const [chatSessionId, setChatSessionId] = useState('')
  const [chatLoading, setChatLoading] = useState(false)
  const [selectedPhrase, setSelectedPhrase] = useState('')
  const [sheetHeight, setSheetHeight] = useState(50)
  const touchStartY = useRef(0)
  const currentHeight = useRef(50)

  function handleSheetTouchStart(e) {
    touchStartY.current = e.touches[0].clientY
    currentHeight.current = sheetHeight
  }

  function handleSheetTouchMove(e) {
    const deltaY = e.touches[0].clientY - touchStartY.current
    const vhDelta = (deltaY / window.innerHeight) * 100
    let newHeight = currentHeight.current - vhDelta
    if (newHeight < 30) newHeight = 30
    if (newHeight > 90) newHeight = 90
    setSheetHeight(newHeight)
  }
  const quickPrompts = [
    '帮我解释这个语法点',
    '陪我做一段口语对话',
    '把这句话改写得更自然',
    '给我 3 个相似表达'
  ]

  const docLanguage = useMemo(() => {
    if (doc?.target_language) {
      return languageCodeMap[doc.target_language] || 'spanish'
    }
    return languageCodeMap[onboardingProfile?.lang] || 'spanish'
  }, [doc, onboardingProfile])

  useEffect(() => {
    if (chatOnlyMode) {
      setDoc(null)
      setError('')
      setLoading(false)
      setActiveTab('chat')
      return
    }

    setLoading(true)
    api.getDoc(docId)
      .then((result) => setDoc(result))
      .catch((loadError) => setError(loadError.message || '加载失败'))
      .finally(() => setLoading(false))
  }, [chatOnlyMode, docId])


  useEffect(() => {
    if (activeTab === 'note' && selectedData) {
      let canceled = false
      setFetchNoteLoading(true)
      api.listBookmarks({
        language: docLanguage.replace(/ian$/, '').replace(/ish$/, ''),
        content: selectedData.word,
        itemType: 'word'
      }).then(res => {
        if(canceled) return
        if (res.items && res.items.length > 0) {
          setNoteId(res.items[0].id)
          setNoteInput(res.items[0].note || '')
        } else {
          setNoteId(null)
          setNoteInput('')
        }
      }).catch(e => console.error("Fetch note error", e)).finally(() => {
        if(!canceled) setFetchNoteLoading(false)
      })
      return () => { canceled = true }
    }
  }, [activeTab, selectedData, docLanguage])


    async function selectToken(token, sentenceText) {
    setSelectedPhrase('')
    const nextToken = { ...token, sentenceText }
    setSelectedToken(nextToken)
    setActiveTab('word')
    setNoteInput(''); setNoteId(null); setNoteSaved(false)
    setDeepAnalysis('')
    setChatMessages([])
    setWordLoading(true)
    try {
      const result = await api.wordLookup({ tokenId: token.token_id, docId: Number(docId), language: docLanguage })
      const definitions = result.definitions || []
      const firstDefinition = definitions[0] || {}
      setSelectedData({
        word: token.text,
        lemma: token.lemma || token.text,
        pos: token.pos || '',
        posDetail: result.basic ? `${result.basic.pos || ''} · ${result.basic.morph || ''}`.replace(/^ · | · $/g, '') : '',
        meaning: firstDefinition.definition || '暂时还未收录该单词哦～',
        meaningFull: definitions.map((item) => `（${item.pos}）${item.definition}`).join('；'),
        example: firstDefinition.example || sentenceText,
        conjugations: flattenConjugations(result.conjugations),
        tokenId: token.token_id
      })
    } catch (lookupError) {
      setSelectedData({
        word: token.text,
        lemma: token.lemma || token.text,
        pos: token.pos || '',
        posDetail: '',
        meaning: lookupError.message === '没找到这个词' ? '暂时还未收录该单词哦～' : (lookupError.message || '查询失败'),
        meaningFull: '',
        example: sentenceText,
        conjugations: [],
        tokenId: token.token_id
      })
    } finally {
      setWordLoading(false)
    }
  }



  async function saveUserNote() {
    if (!selectedData) return
    setSaveNoteLoading(true)
    setNoteSaved(false)
    try {
      if (noteId) {
        await api.updateBookmarkNote(noteId, { note: noteInput })
      } else {
        const lang = docLanguage.replace(/ian$/, '').replace(/ish$/, '')
        const res = await api.addBookmark({
          content: selectedData.word,
          itemType: selectedData.isPhrase ? 'sentence' : 'word',
          sentence: selectedData.example,
          language: lang,
          docId: Number(docId),
          note: noteInput
        })
        if (res.message === "已在收藏中") {
          await api.updateBookmarkNote(res.id, { note: noteInput })
          setNoteId(res.id)
        } else if (res.id) {
          setNoteId(res.id)
        }
      }
      setNoteSaved(true)
      setTimeout(() => setNoteSaved(false), 2000)
    } catch(e) {
      alert("保存失败: " + e.message)
    } finally {
      setSaveNoteLoading(false)
    }
  }

  async function saveBookmark() {
    if (!selectedData) {
      return
    }
    await api.addBookmark({
      content: selectedData.word,
      itemType: 'word',
      sentence: selectedData.example,
      language: docLanguage.replace(/ian$/, '').replace(/ish$/, ''),
      docId: Number(docId)
    })
  }

  async function requestDeepAnalysis() {
    if (!selectedData?.tokenId) {
      return
    }
    setDeepLoading(true)
    try {
      const result = await api.wordDeep({
        tokenId: selectedData.tokenId,
        docId: Number(docId),
        language: docLanguage
      })
      setDeepAnalysis(result.explanation || '暂无更深层解析')
    } catch (deepError) {
      setDeepAnalysis(deepError.message || '深度解析失败')
    } finally {
      setDeepLoading(false)
    }
  }

  async function sendChat() {
    if (!chatInput.trim()) {
      return
    }
    const message = chatInput.trim()
    setChatMessages(prev => [...prev, { role: 'user', content: message }])
    setChatInput('')

    try {
      setChatLoading(true)
      const result = await api.chatSendSync({
        message: message,
        sessionId: chatSessionId,
        language: docLanguage,
        docContext: selectedData?.example || ''
      })
      setChatSessionId(result.session_id || '')
      setChatMessages(prev => [...prev, { role: 'ai', content: result.reply || '暂时没有收到回复。' }])
    } catch (chatError) {
      setChatMessages(prev => [...prev, { role: 'ai', content: chatError.message || 'AI 暂时不可用，请稍后重试。' }])
    } finally {
      setChatLoading(false)
    }
  }

  function useQuickPrompt(prompt) {
    setChatInput(prompt)
  }

  function speakWord() {
    if (!selectedData?.word || !window.speechSynthesis) {
      return
    }
    const utter = new SpeechSynthesisUtterance(selectedData.word)
    utter.lang = docLanguage === 'french' ? 'fr-FR' : docLanguage === 'english' ? 'en-US' : 'es-ES'
    window.speechSynthesis.cancel()
    window.speechSynthesis.speak(utter)
  }

  if (loading) {
    return <LoadingBlock label="正在加载文档" />
  }

  if (!chatOnlyMode && (error || !doc)) {
    return <div className="error-block">{error || '文档不存在'}</div>
  }

  return (
    <div className="reader-page">
      {chatOnlyMode ? (
        <div className="chat-page-header">
          <div>
            <div className="eyebrow">AI 智能体</div>
            <h1 className="chat-page-title">开始一段对话</h1>
            <p className="chat-page-desc">不选材料也可以直接提问，适合问语法、练表达、做例句改写。</p>
          </div>
          <button className="chat-back-btn" onClick={() => navigate(-1)} type="button" aria-label="返回上一页"><ArrowLeft size={18} /></button>
        </div>
      ) : (
        <PageHeader
          eyebrow="沉浸阅读"
          title={location.state?.title || doc.title || '材料标题'}
          description="点击单词即可打开词义卡片，在阅读、语法说明和语笺之间快速切换，保持专注不断线。"
          actions={<button className="icon-button" onClick={() => navigate(-1)} type="button"><ArrowLeft size={20} /></button>}
        />
      )}

      {!chatOnlyMode ? (
        <SectionCard className="reader-card">
          {(doc.sentences || []).map((sentence, index) => (
            <p 
              key={sentence.id || index} 
              className={`sentence-line ${selectedPhrase === sentence.text ? 'sentence-line--active' : ''}`}
            >
              <button 
                className="sentence-action-btn" 
                onClick={(e) => {
                  e.stopPropagation()
                  setSelectedPhrase(sentence.text)
                  setSelectedToken(null)
                  setSelectedData({
                    word: sentence.text,
                    lemma: sentence.text,
                    pos: 'Sentence',
                    posDetail: '',
                    meaning: '整句解析：请在【AI】标签下向大模型提问。',
                    meaningFull: '',
                    example: sentence.text,
                    conjugations: [],
                    tokenId: null,
                    isPhrase: true
                  })
                  setActiveTab('chat')
                  setChatMessages([])
                }}
                title="分析此句"
                type="button"
              >
                <Sparkle size={14} weight="fill" />
              </button>
              {(sentence.tokens || []).map((token) => (
                <span
                  key={token.token_id}
                  className={selectedToken?.token_id === token.token_id ? 'token-chip token-chip--active' : 'token-chip'}
                  onClick={(e) => {
                    e.stopPropagation()
                    const sel = window.getSelection()
                    if (sel && sel.toString().trim().length > 0) return // Ignore click if selecting
                    selectToken(token, sentence.text)
                  }}
                  style={{ cursor: 'pointer' }}
                >
                  {token.text}
                </span>
              ))}
            </p>
          ))}
        </SectionCard>
      ) : null}

      {chatOnlyMode ? (
        <div className="chat-only-stack">
          <SectionCard className="chat-hero-card">
            <div className="chat-hero-card__top">
              <div>
                <div className="eyebrow">自由对话</div>
                <h3>和 AI 练习表达</h3>
                <p className="chat-hero-card__copy">现在可以直接问语法、做改写、练口语，或者让 AI 按你的目标语言陪练。</p>
              </div>
              <div className="chat-hero-badge"><ChatCircleText size={18} /> AI</div>
            </div>

            <div className="chat-quick-grid">
              {quickPrompts.map((prompt) => (
                <button key={prompt} className="chat-quick-chip" onClick={() => useQuickPrompt(prompt)} type="button">{prompt}</button>
              ))}
            </div>
          </SectionCard>

          <SectionCard className="chat-compose-card">
            <label className="compose-field">
              <span className="compose-field__label">想问什么？</span>
              <textarea className="compose-field__textarea" rows="6" value={chatInput} onChange={(event) => setChatInput(event.target.value)} placeholder="比如：帮我解释一下法语虚拟式；或者陪我做一段西语对话。" />
            </label>
            <ActionButton onClick={sendChat} disabled={chatLoading}>{chatLoading ? '发送中…' : '发送问题'}</ActionButton>
          </SectionCard>

          <SectionCard className="chat-reply-card">
            <div className="sheet-header">
              <div>
                <div className="eyebrow">AI 回复</div>
                <h3>{chatMessages.length > 0 ? '继续聊下去' : '等你发起第一句'}</h3>
              </div>
            </div>
            
            {chatMessages.length > 0 ? (
              <div className="chat-history">
                {chatMessages.map((msg, i) => (
                  <div key={i} className={`chat-bubble-row ${msg.role === 'user' ? 'chat-bubble-row--user' : 'chat-bubble-row--ai'}`}>
                    <div className="chat-bubble">
                      {msg.role === 'user' ? msg.content : <MarkdownRenderer content={msg.content} />}
                    </div>
                  </div>
                ))}
              </div>
            ) : (
              <div className="quote-box quote-box--analysis chat-reply-box chat-reply-box--empty">你可以直接提问语法、词义、表达改写，或者让 AI 和你做目标语言对话。</div>
            )}

          </SectionCard>
        </div>
      ) : null}

      {(selectedToken || selectedPhrase) && !chatOnlyMode ? (
        <section className="section-card sheet-card" style={{ maxHeight: `${sheetHeight}vh` }}>
          <div className="sheet-drag-handle" onTouchStart={handleSheetTouchStart} onTouchMove={handleSheetTouchMove}><div className="sheet-drag-bar"></div></div>
          <div className="sheet-header">
            <div>
              <div className="eyebrow">{selectedPhrase ? '当前划选' : '当前词项'}</div>
              <h3>{selectedData?.word || selectedToken?.text || selectedPhrase}</h3>
            </div>
            <div className="chip-row">
              <button className={activeTab === 'word' ? 'chip chip--active' : 'chip'} onClick={() => setActiveTab('word')} type="button"><BookOpen size={15} /> 词义</button>
              <button className={activeTab === 'note' ? 'chip chip--active' : 'chip'} onClick={() => setActiveTab('note')} type="button"><FloppyDisk size={15} /> 语笺</button>
              <button className={activeTab === 'chat' ? 'chip chip--active' : 'chip'} onClick={() => setActiveTab('chat')} type="button"><ChatCircleText size={15} /> AI</button>
            </div>
          </div>

          {wordLoading ? <LoadingBlock label="正在查询词典" /> : null}

          {activeTab === 'word' && selectedData ? (
            <div className="detail-stack">
              <div className="definition-box">
                <strong>{selectedData.lemma}</strong>
                <span>{selectedData.posDetail || selectedData.pos}</span>
                <p>{selectedData.meaning || '暂无释义'}</p>
                {selectedData.meaningFull ? <small>{selectedData.meaningFull}</small> : null}
              </div>
              <div className="quote-box">{selectedData.example}</div>
              {selectedData.conjugations.length ? (
                <div className="list-stack">
                  {selectedData.conjugations.map((item) => (
                    <div key={item.pronoun} className="inline-card">{item.pronoun} · {item.form}</div>
                  ))}
                </div>
              ) : null}
              <div className="inline-actions">
                <ActionButton tone="soft" onClick={speakWord}><SpeakerHigh size={18} /> 朗读</ActionButton>
                <ActionButton tone="soft" onClick={saveBookmark}><FloppyDisk size={18} /> 快速收藏</ActionButton>
                <ActionButton tone="soft" onClick={requestDeepAnalysis} disabled={deepLoading}><Sparkle size={18} /> {deepLoading ? '解析中...' : '更多解析'}</ActionButton>
              </div>
              {deepAnalysis ? <MarkdownRenderer content={deepAnalysis} className="quote-box quote-box--analysis" /> : null}
            </div>
          ) : null}

          {activeTab === 'note' ? (
            <div className="detail-stack">
              {fetchNoteLoading ? (
                <div className="quote-box quote-box--analysis">正在加载笔记...</div>
              ) : (
                <>
                  <label className="compose-field">
                    <span className="compose-field__label">我的笔记</span>
                    <textarea
                      className="compose-field__textarea"
                      rows="5"
                      value={noteInput}
                      onChange={(e) => setNoteInput(e.target.value)}
                      placeholder="在这里记录你的思考、记忆法或用法..."
                    />
                  </label>
                  <ActionButton onClick={saveUserNote} disabled={saveNoteLoading}>
                    {saveNoteLoading ? '保存中...' : (noteSaved ? '已保存！' : (noteId ? '更新生词笔记' : '保存到生词本'))}
                  </ActionButton>
                </>
              )}
            </div>
          ) : null}

          {activeTab === 'chat' ? (
            <div className="chat-tab-container">
              <div className="chat-history-scrollable">
                {chatMessages.length > 0 ? (
                  <div className="chat-history">
                    {chatMessages.map((msg, i) => (
                      <div key={i} className={`chat-bubble-row ${msg.role === 'user' ? 'chat-bubble-row--user' : 'chat-bubble-row--ai'}`}>
                        <div className="chat-bubble">
                          {msg.role === 'user' ? msg.content : <MarkdownRenderer content={msg.content} />}
                        </div>
                      </div>
                    ))}
                  </div>
                ) : (
                  <div className="chat-empty-hint">你可以继续追问关于这个词的变位、用法、或者语法规则等。</div>
                )}
              </div>

              <div className="chat-input-sticky">
                <div className="compact-chat-input-wrapper">
                  <textarea
                    className="compact-chat-textarea"
                    rows={chatInput.trim().length > 0 ? 2 : 1}
                    value={chatInput}
                    onChange={(event) => setChatInput(event.target.value)}
                    placeholder="继续追问这个词..."
                  />
                  <button className="compact-chat-send-btn" onClick={sendChat} disabled={chatLoading || !chatInput.trim()}>
                    {chatLoading ? <CircleNotch className="spin" size={20} /> : <PaperPlaneRight size={20} weight="fill" />}
                  </button>
                </div>
              </div>
            </div>
          ) : null}
        </section>
      ) : null}
    </div>
  )
}