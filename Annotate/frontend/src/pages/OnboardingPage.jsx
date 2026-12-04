import { useMemo, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { useApp } from '../context/AppContext'

const optionGroups = {
  age: [
    { label: '中小学生', value: 'student_k12' },
    { label: '大学生', value: 'student_uni' },
    { label: '上班族', value: 'worker' },
    { label: '其他', value: 'other' }
  ],
  purpose: [
    { label: '兴趣学习', value: 'interest' },
    { label: '学校要求', value: 'school' },
    { label: '考级考证', value: 'exam' },
    { label: '工作需要', value: 'work' }
  ],
  lang: [
    { label: '英语', value: 'English' },
    { label: '法语', value: 'French' },
    { label: '西班牙语', value: 'Spanish' },
    { label: '日语', value: 'Japanese' }
  ],
  level: [
    { label: '零基础', value: 'zero' },
    { label: '初学入门', value: 'beginner' },
    { label: '中级水平', value: 'intermediate' },
    { label: '高级流利', value: 'advanced' }
  ]
}

export default function OnboardingPage() {
  const navigate = useNavigate()
  const { saveOnboarding } = useApp()
  const [selections, setSelections] = useState({ age: '', purpose: '', lang: '', level: '' })

  const canSubmit = useMemo(() => Object.values(selections).every(Boolean), [selections])

  function selectOption(field, value) {
    setSelections((current) => ({ ...current, [field]: value }))
  }

  function submit() {
    if (!canSubmit) {
      return
    }
    saveOnboarding(selections)
    navigate('/home', { replace: true })
  }

  return (
    <div className="intro-page">
      <div className="auth-glow" />

      <div className="intro-scroll-area">
        <div className="intro-hero">
          <div className="intro-hero-title">Hi，你是</div>
          <div className="intro-hero-title">第一次使用语笺吗？</div>
          <div className="intro-hero-sub">我们先了解一下你的学习背景，这样首页、语笺和复习内容会更贴近你现在的节奏。</div>
        </div>

        {[
          ['age', '你的年龄阶段？', '01'],
          ['purpose', '主要使用目的？', '02'],
          ['lang', '想学习的语言？', '03'],
          ['level', '目前的学习程度？', '04']
        ].map(([field, title, index]) => (
          <div className="intro-section" key={field}>
            <div className="section-header">
              <div className="section-index">{index}</div>
              <div className="section-title">{title}</div>
            </div>

            <div className="intro-chips-wrap">
              {optionGroups[field].map((item) => (
                <button
                  key={item.value}
                  className={selections[field] === item.value ? 'intro-chip intro-chip--active' : 'intro-chip'}
                  onClick={() => selectOption(field, item.value)}
                  type="button"
                >
                  {item.label}
                </button>
              ))}
            </div>
          </div>
        ))}

        <div className="bottom-spacer" />
      </div>

      <div className="footer footer--web">
        <div className="footer-inner">
          <button className={canSubmit ? 'btn-start' : 'btn-start btn-start-disabled'} onClick={submit} type="button" disabled={!canSubmit}>
            <span className="btn-text">{canSubmit ? '开启语笺 →' : '请完成以上选择'}</span>
          </button>
        </div>
      </div>
    </div>
  )
}