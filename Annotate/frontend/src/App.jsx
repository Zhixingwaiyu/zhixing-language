import { useRef, useState } from 'react'
import { Navigate, Route, Routes, useLocation, useNavigate } from 'react-router-dom'
import { BookOpen, ChatCircleDots, House, User } from '@phosphor-icons/react'
import { useApp } from './context/AppContext'
import logoImage from '../logo-mark.png'
import LoginPage from './pages/LoginPage'
import OnboardingPage from './pages/OnboardingPage'
import HomePage from './pages/HomePage'
import LibraryPage from './pages/LibraryPage'
import ReaderPage from './pages/ReaderPage'
import ReviewPage from './pages/ReviewPage'
import NotebookPage from './pages/NotebookPage'
import ProfilePage from './pages/ProfilePage'
import { Link } from 'react-router-dom'
import { api } from './lib/api'

const tabItems = [
  { to: '/home', key: 'home', label: '首页', icon: House },
  { to: '/library', key: 'library', label: '学习库', icon: BookOpen },
  { to: '/review', key: 'review', label: '练习', icon: ChatCircleDots },
  { to: '/profile', key: 'profile', label: '我的', icon: User }
]

function RequireAuth({ children }) {
  const { isAuthenticated, booting } = useApp()
  const location = useLocation()

  if (booting) {
    return <div className="boot-screen">正在恢复登录状态...</div>
  }

  if (!isAuthenticated) {
    return <Navigate to="/login" replace state={{ from: location.pathname }} />
  }

  return children
}

function AppShell({ children }) {
  const location = useLocation()
  const navigate = useNavigate()
  const { onboardingProfile, guestMode } = useApp()
  const [showUploadSheet, setShowUploadSheet] = useState(false)
  const [uploading, setUploading] = useState(false)
  const fileInputRef = useRef(null)
  const hideTabbar = location.pathname === '/login' || location.pathname === '/onboarding' || location.pathname.startsWith('/reader')
  const activePath = location.pathname

  function openUploadSheet() {
    setShowUploadSheet(true)
  }

  function closeUploadSheet() {
    if (!uploading) {
      setShowUploadSheet(false)
    }
  }

  function goToHomeComposer(mode, notice) {
    closeUploadSheet()
    navigate('/home', { state: { openUpload: true, uploadMode: mode, notice } })
  }

  async function handleGlobalFileUpload(event) {
    const file = event.target.files?.[0]
    if (!file) {
      return
    }

    event.target.value = ''

    if (guestMode) {
      goToHomeComposer('text', '访客模式下不上传真实材料，先体验界面；登录后即可正常解析。')
      return
    }

    try {
      setUploading(true)
      const result = await api.upload({
        file,
        title: file.name,
        targetLanguage: onboardingProfile?.lang || 'Spanish',
        level: onboardingProfile?.level || 'beginner',
        purpose: onboardingProfile?.purpose || ''
      })
      setShowUploadSheet(false)
      navigate(`/reader/${result.id}`, { state: { title: file.name } })
    } finally {
      setUploading(false)
    }
  }

  return (
    <div className="app-shell">
      <div className="app-background" />
      <input ref={fileInputRef} className="hidden-input" type="file" accept=".pdf,.txt,.md,.csv,.jpg,.jpeg,.png" onChange={handleGlobalFileUpload} />
      <main className={hideTabbar ? 'page-frame page-frame--full' : 'page-frame'}>{children}</main>
      {!hideTabbar ? (
        <>
          {showUploadSheet ? <button className="upload-sheet-mask" onClick={closeUploadSheet} type="button" aria-label="关闭上传菜单" /> : null}

          {showUploadSheet ? (
            <div className="upload-sheet-wrap">
              <div className="upload-sheet-handle" />
              <div className="upload-sheet-title">导入新材料</div>
              <div className="upload-sheet-subtitle">支持文件、文本或链接导入</div>
              <div className="upload-sheet-actions">
                <button className="upload-sheet-action" onClick={() => fileInputRef.current?.click()} type="button" disabled={uploading}>
                  <span className="upload-sheet-action__title">上传文件</span>
                  <span className="upload-sheet-action__hint">PDF / TXT / 图片</span>
                </button>
                <button className="upload-sheet-action" onClick={() => goToHomeComposer('text')} type="button">
                  <span className="upload-sheet-action__title">粘贴文本</span>
                  <span className="upload-sheet-action__hint">直接贴入文章内容</span>
                </button>
                <button className="upload-sheet-action" onClick={() => goToHomeComposer('url')} type="button">
                  <span className="upload-sheet-action__title">网页链接</span>
                  <span className="upload-sheet-action__hint">输入文章 URL</span>
                </button>
              </div>
              <button className="upload-sheet-cancel" onClick={closeUploadSheet} type="button" disabled={uploading}>{uploading ? '上传中…' : '取消'}</button>
            </div>
          ) : null}

          <div className="tabbar-wrap">
            <nav className="tabbar">
            {tabItems.slice(0, 2).map((item) => {
              const active = activePath === item.to
              const Icon = item.icon
              return (
                <Link key={item.to} className="tab-item" to={item.to}>
                  <span className={active ? 'tab-svg-icon tab-svg-icon--active' : 'tab-svg-icon'}><Icon size={24} weight="regular" /></span>
                  <span className={active ? 'label label-active' : 'label'}>{item.label}</span>
                  {active ? <span className="active-underline" /> : null}
                </Link>
              )
            })}

            <button className="tab-item tab-center" onClick={openUploadSheet} type="button" aria-label="打开上传菜单">
              <span className="center-btn">
                <img className="center-logo" src={logoImage} alt="语笺" />
              </span>
              <span className="label">上传</span>
            </button>

            {tabItems.slice(2).map((item) => {
              const active = activePath === item.to
              const Icon = item.icon
              return (
                <Link key={item.to} className="tab-item" to={item.to}>
                  <span className={active ? 'tab-svg-icon tab-svg-icon--active' : 'tab-svg-icon'}><Icon size={24} weight="regular" /></span>
                  <span className={active ? 'label label-active' : 'label'}>{item.label}</span>
                  {active ? <span className="active-underline" /> : null}
                </Link>
              )
            })}
            </nav>
          </div>
        </>
      ) : null}
    </div>
  )
}

export default function App() {
  const { isAuthenticated, onboardingProfile, booting } = useApp()

  if (booting) {
    return <div className="boot-screen">正在恢复登录状态...</div>
  }

  return (
    <AppShell>
      <Routes>
        <Route path="/login" element={<LoginPage />} />
        <Route
          path="/onboarding"
          element={
            <RequireAuth>
              <OnboardingPage />
            </RequireAuth>
          }
        />
        <Route
          path="/home"
          element={
            <RequireAuth>
              <HomePage />
            </RequireAuth>
          }
        />
        <Route
          path="/library"
          element={
            <RequireAuth>
              <LibraryPage />
            </RequireAuth>
          }
        />
        <Route
          path="/reader"
          element={
            <RequireAuth>
              <ReaderPage />
            </RequireAuth>
          }
        />
        <Route
          path="/reader/:docId"
          element={
            <RequireAuth>
              <ReaderPage />
            </RequireAuth>
          }
        />
        <Route
          path="/review"
          element={
            <RequireAuth>
              <ReviewPage />
            </RequireAuth>
          }
        />
        <Route
          path="/notebook"
          element={
            <RequireAuth>
              <NotebookPage />
            </RequireAuth>
          }
        />
        <Route
          path="/profile"
          element={
            <RequireAuth>
              <ProfilePage />
            </RequireAuth>
          }
        />
        <Route
          path="*"
          element={<Navigate to={isAuthenticated ? (onboardingProfile ? '/home' : '/onboarding') : '/login'} replace />}
        />
      </Routes>
    </AppShell>
  )
}