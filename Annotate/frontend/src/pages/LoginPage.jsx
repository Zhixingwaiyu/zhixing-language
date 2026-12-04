import { useState } from 'react'
import { useLocation, useNavigate } from 'react-router-dom'
import logoImage from '../../logo-mark.png'
import { api } from '../lib/api'
import { useApp } from '../context/AppContext'

const initialForm = {
  username: '',
  usernameOrEmail: '',
  email: '',
  password: ''
}

export default function LoginPage() {
  const navigate = useNavigate()
  const location = useLocation()
  const { enterGuestMode, hydrateUser, onboardingProfile } = useApp()
  const [isLogin, setIsLogin] = useState(true)
  const [form, setForm] = useState(initialForm)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  function handleGuestEnter() {
    enterGuestMode()
    navigate(onboardingProfile ? '/home' : '/onboarding', { replace: true })
  }

  function updateField(key, value) {
    setForm((current) => ({ ...current, [key]: value }))
    setError('')
  }

  async function handleSubmit(event) {
    event.preventDefault()
    if (loading) {
      return
    }

    try {
      setLoading(true)
      if (isLogin) {
        if (!form.usernameOrEmail.trim() || !form.password) {
          throw new Error('请输入用户名或邮箱以及密码')
        }
        await api.login({ usernameOrEmail: form.usernameOrEmail.trim(), password: form.password })
        await hydrateUser()
        navigate(onboardingProfile ? location.state?.from || '/home' : '/onboarding', { replace: true })
      } else {
        if (!form.username.trim() || !form.email.trim() || !form.password) {
          throw new Error('请完整填写用户名、邮箱和密码')
        }
        await api.register({ username: form.username.trim(), email: form.email.trim(), password: form.password })
        await api.login({ usernameOrEmail: form.username.trim(), password: form.password })
        await hydrateUser()
        navigate('/onboarding', { replace: true })
      }
    } catch (submitError) {
      setError(submitError.message || '提交失败')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="auth-page">
      <div className="auth-glow" />

      <div className="auth-scroll-area">
        <div className="auth-hero auth-hero--mini auth-hero--wechat">
          <div className="auth-brand-row">
            <img className="auth-brand-logo" src={logoImage} alt="语笺" />
            <div className="hero-label">语笺 · 语言探索</div>
          </div>
          <h1>{isLogin ? '欢迎回来 👋' : '创建账号 ✨'}</h1>
          <p>{isLogin ? '继续你的语言探索之旅' : '填写信息，开启你的第一步'}</p>
        </div>

        <div className="chips-wrap auth-mode-tabs auth-mode-tabs--wechat">
          <button className={isLogin ? 'chip chip--active' : 'chip'} onClick={() => { setIsLogin(true); setForm(initialForm) }} type="button">登录</button>
          <button className={!isLogin ? 'chip chip--active' : 'chip'} onClick={() => { setIsLogin(false); setForm(initialForm) }} type="button">注册</button>
        </div>

        <form className="auth-form auth-form--stack auth-form--wechat" onSubmit={handleSubmit}>
          {!isLogin ? (
            <div className="auth-section">
              <div className="section-header">
                <div className="section-index">01</div>
                <div className="section-title">用户名</div>
              </div>
              <div className="field-wrap">
                <input className="field-input" value={form.username} onChange={(event) => updateField('username', event.target.value)} placeholder="3-64 位字母或数字" />
              </div>
            </div>
          ) : null}

          <div className="auth-section">
            <div className={isLogin ? 'section-header' : 'section-header section-header-mt'}>
              <div className="section-index">{isLogin ? '01' : '02'}</div>
              <div className="section-title">{isLogin ? '用户名 / 邮箱' : '邮箱地址'}</div>
            </div>
            <div className="field-wrap">
              <input
                className="field-input"
                value={isLogin ? form.usernameOrEmail : form.email}
                onChange={(event) => updateField(isLogin ? 'usernameOrEmail' : 'email', event.target.value)}
                placeholder={isLogin ? '输入用户名或邮箱' : 'your@email.com'}
              />
            </div>
          </div>

          <div className="auth-section">
            <div className="section-header section-header-mt">
              <div className="section-index">{isLogin ? '02' : '03'}</div>
              <div className="section-title">密码</div>
            </div>
            <div className="field-wrap">
              <input className="field-input" type="password" value={form.password} onChange={(event) => updateField('password', event.target.value)} placeholder={isLogin ? '输入密码' : '至少 8 位，含字母和数字'} />
            </div>
          </div>

          {error ? <div className="error-box"><span className="error-text">⚠ {error}</span></div> : null}
          <div className="bottom-spacer" />

          <div className="footer footer--web">
            <div className="footer-inner">
              <button className={loading ? 'btn-start btn-start-disabled' : 'btn-start'} type="submit" disabled={loading}>
                <span className="btn-text">{loading ? '处理中…' : isLogin ? '登录 →' : '注册并登录 →'}</span>
              </button>
              <button className="btn-skip" onClick={handleGuestEnter} type="button">
                <span className="btn-skip-text">暂时跳过，体验演示模式</span>
              </button>
            </div>
          </div>
        </form>
      </div>
    </div>
  )
}