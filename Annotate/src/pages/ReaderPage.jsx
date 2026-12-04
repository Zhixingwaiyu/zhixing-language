import { useEffect, useMemo, useState } from 'react'
import { useLocation, useNavigate, useParams } from 'react-router-dom'
import { ArrowLeft, BookOpen, ChatCircleText, FloppyDisk, SpeakerHigh, Sparkle } from '@phosphor-icons/react'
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
  const [analysis, setAnalysis] = useState('')
  const [deepAnalysis, setDeepAnalysis] = useState('')
  const [deepLoading, setDeepLoading] = useState(false)
  const [chatInput, setChatInput] = useState('')
  const [chatMessages, setChatMessages] = useState([])
  const [chatSessionId, setChatSessionId] = useState('')
  const [chatLoading, setChatLoading] = useState(false)
  const quickPrompts = [
    '帮我解释这个语法点',
    '陪我做一段口语对话',
    '把这句话改写得更自然',
    '给我 3 个相似表达'
  ]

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

  const docLanguage = useMemo(() => {
    if (doc?.target_language) {
      return languageCodeMap[doc.target_language] || 'spanish'
    }
    return languageCodeMap[onboardingProfile?.lang] || 'spanish'
  }, [doc, onboardingProfile])

  async function selectToken(token, sentenceText) {
    const nextToken = { ...token, sentenceText }
    setSelectedToken(nextToken)
    setActiveTab('word')
    setAnalysis('')
    setDeepAnalysis('')
    setChatMessages([])
    setWordLoading(true)
    try {
      const result = await api.wordLookup({ charPos: token.start_char, docId: Number(docId), language: docLanguage })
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

  async function requestAnalysis() {
    if (!selectedData) {
      return
    }
    setAnalysis('分析中...')
    try {
      const result = await api.chatAnalyzeSync({
        selected: selectedData.word,
        language: docLanguage,
        sentence: selectedData.example,
        paragraph: ''
      })
      setAnalysis(result.analysis || '暂无分析结果')
    } catch (analysisError) {
      setAnalysis(analysisError.message || '分析失败')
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
            <p key={sentence.id || index} className="sentence-line">
              {(sentence.tokens || []).map((token) => (
                <button
                  key={token.token_id}
                  className={selectedToken?.token_id === token.token_id ? 'token-chip token-chip--active' : 'token-chip'}
                  onClick={() => selectToken(token, sentence.text)}
                  type="button"
                >
                  {token.text}
                </button>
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

      {selectedToken && !chatOnlyMode ? (
        <SectionCard className="sheet-card">
          <div className="sheet-header">
            <div>
              <div className="eyebrow">当前词项</div>
              <h3>{selectedData?.word || selectedToken.text}</h3>
            </div>
            <div className="chip-row">
              <button className={activeTab === 'word' ? 'chip chip--active' : 'chip'} onClick={() => setActiveTab('word')} type="button"><BookOpen size={15} /> 词义</button>
              <button className={activeTab === 'note' ? 'chip chip--active' : 'chip'} onClick={() => { setActiveTab('note'); if (!analysis) { requestAnalysis() } }} type="button"><Sparkle size={15} /> 语笺</button>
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
                <ActionButton tone="soft" onClick={saveBookmark}><FloppyDisk size={18} /> 保存到语笺</ActionButton>
                <ActionButton tone="soft" onClick={requestDeepAnalysis} disabled={deepLoading}><Sparkle size={18} /> {deepLoading ? '解析中...' : '更多解析'}</ActionButton>
              </div>
              {deepAnalysis ? <MarkdownRenderer content={deepAnalysis} className="quote-box quote-box--analysis" /> : null}
            </div>
          ) : null}

          {activeTab === 'note' ? (analysis ? <MarkdownRenderer content={analysis} className="quote-box quote-box--analysis" /> : <div className="quote-box quote-box--analysis">切换到该标签后会生成 AI 分析。</div>) : null}

          {activeTab === 'chat' ? (
            <div className="detail-stack">
              <label className="compose-field">
                <span className="compose-field__label">继续追问这个词</span>
                <textarea className="compose-field__textarea compose-field__textarea--compact" rows="4" value={chatInput} onChange={(event) => setChatInput(event.target.value)} placeholder="比如：这个词在这句话里为什么是这个变位？" />
              </label>
              <ActionButton onClick={sendChat} disabled={chatLoading}>{chatLoading ? '发送中…' : '发送问题'}</ActionButton>
              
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
              ) : null}

            </div>
          ) : null}
        </SectionCard>
      ) : null}
    </div>
  )
}