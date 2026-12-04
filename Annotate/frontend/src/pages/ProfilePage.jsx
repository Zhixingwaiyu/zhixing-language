import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { SignOut } from '@phosphor-icons/react'
import logoImage from '../../logo-mark.png'
import { api } from '../lib/api'
import { useApp } from '../context/AppContext'

const langLabelMap = {
  Spanish: '西班牙语',
  French: '法语',
  English: '英语',
  Japanese: '日语',
  Korean: '韩语',
  Russian: '俄语'
}

const purposeLabelMap = {
  interest: '兴趣学习',
  school: '学校要求',
  exam: '考级考证',
  work: '工作需要'
}

const ageLabelMap = {
  student_k12: '中小学生',
  student_uni: '大学生',
  worker: '上班族',
  other: '其他'
}

const levelLabelMap = {
  zero: '零基础',
  beginner: '初学入门',
  intermediate: '中级水平',
  advanced: '高级流利'
}

export default function ProfilePage() {
  const navigate = useNavigate()
  const { guestMode, user, onboardingProfile, resetAuth } = useApp()
  const [stats, setStats] = useState({ words: 0, sentences: 0, docs: 0 })

  useEffect(() => {
    if (guestMode) {
      setStats({ words: 18, sentences: 6, docs: 3 })
      return
    }

    Promise.all([
      api.listDocs(),
      api.listBookmarks({ itemType: 'word' }),
      api.listBookmarks({ itemType: 'sentence' })
    ]).then(([docRes, wordRes, sentenceRes]) => {
      setStats({
        docs: (docRes || []).length,
        words: wordRes.total || (wordRes.items || []).length,
        sentences: sentenceRes.total || (sentenceRes.items || []).length
      })
    }).catch(() => {
      setStats({ words: 0, sentences: 0, docs: 0 })
    })
  }, [guestMode])

  async function logout() {
    if (!guestMode) {
      await api.logout()
    }
    resetAuth()
    navigate('/login', { replace: true })
  }

  const languageLabel = langLabelMap[onboardingProfile?.lang] || onboardingProfile?.lang || '西班牙语'
  const purposeLabel = purposeLabelMap[onboardingProfile?.purpose] || '兴趣学习'
  const ageLabel = ageLabelMap[onboardingProfile?.age] || '其他'
  const levelLabel = levelLabelMap[onboardingProfile?.level] || '初学入门'
  const streakDays = guestMode ? 7 : Math.max(1, stats.docs)
  const learnedMinutes = guestMode ? 22 : Math.max(0, stats.docs * 8)
  const reviewWords = guestMode ? 12 : stats.words
  const completedSessions = guestMode ? 5 : Math.max(0, stats.docs)
  const materialTitle = guestMode ? '西语对话练习' : (stats.docs ? '继续最近材料' : '暂无材料')
  const progressPercent = guestMode ? 68 : Math.min(100, stats.docs * 18)

  return (
    <div className="profile-page-web">
      <div className="profile-hero-card">
        <div className="profile-hero-top">
          <div className="profile-avatar">
            <img className="profile-avatar-logo" src={logoImage} alt="语笺" />
          </div>

          <div className="profile-user-main">
            <div className="profile-user-name">{user?.username || 'Annotate 学习者'}</div>

            <div className="profile-streak-badge">
              <span className="profile-flame-icon">
                <span className="profile-flame-body" />
                <span className="profile-flame-tip" />
              </span>
              <span className="profile-streak-text">已连续学习 {streakDays} 天</span>
            </div>

            <div className="profile-user-level">当前语言：{languageLabel}</div>
          </div>
        </div>
      </div>

      <section className="profile-section-web">
        <div className="profile-section-title">今日目标</div>
        <div className="goal-card-web">
          <div className="goal-top-web">
            <div className="goal-copy-web">
              <div className="goal-title-web">继续 {materialTitle}</div>
              <div className="goal-subtitle-web">今日目标 30 分钟 · 待复习 {reviewWords} 词</div>
            </div>
            <div className="goal-percent-badge-web">{progressPercent}%</div>
          </div>

          <div className="goal-metrics-web">
            <div className="goal-metric-web">
              <span className="goal-metric-label-web">已学</span>
              <span className="goal-metric-value-web">{learnedMinutes} 分钟</span>
            </div>
            <div className="goal-metric-divider-web" />
            <div className="goal-metric-web">
              <span className="goal-metric-label-web">最近学习</span>
              <span className="goal-metric-value-web">{guestMode ? '今天' : stats.docs ? '最近 1 天' : '尚未开始'}</span>
            </div>
          </div>

          <div className="goal-progress-web">
            <div className="goal-progress-fill-web" style={{ width: `${progressPercent}%` }} />
          </div>
        </div>
      </section>

      <section className="profile-section-web">
        <div className="profile-section-title">学习摘要</div>
        <div className="summary-row-web">
          <div className="summary-card-web">
            <span className="summary-val-web">{learnedMinutes}</span>
            <span className="summary-unit-web">分钟</span>
            <span className="summary-label-web">今日已学</span>
          </div>
          <div className="summary-card-web">
            <span className="summary-val-web">{completedSessions}</span>
            <span className="summary-unit-web">次</span>
            <span className="summary-label-web">本周学习</span>
          </div>
          <div className="summary-card-web">
            <span className="summary-val-web">{reviewWords}</span>
            <span className="summary-unit-web">词</span>
            <span className="summary-label-web">待复习</span>
          </div>
        </div>
      </section>

      <section className="profile-section-web">
        <div className="profile-section-title">语笺</div>
        <div className="stats-row-web">
          <button className="stat-card-web" onClick={() => navigate('/notebook')} type="button">
            <div className="stat-icon-box-web">
              <div className="si-lines-web"><span className="si-line-web" /><span className="si-line-web" /><span className="si-line-web" /></div>
            </div>
            <span className="stat-num-web">{stats.words}</span>
            <span className="stat-label-web">生词</span>
          </button>
          <button className="stat-card-web" onClick={() => navigate('/notebook')} type="button">
            <div className="stat-icon-box-web">
              <div className="si-bookmark-web"><span className="si-bookmark-notch-web" /></div>
            </div>
            <span className="stat-num-web">{stats.sentences}</span>
            <span className="stat-label-web">收藏句</span>
          </button>
          <button className="stat-card-web" onClick={() => navigate('/library')} type="button">
            <div className="stat-icon-box-web">
              <div className="si-grid-web"><span className="si-dot-web" /><span className="si-dot-web" /><span className="si-dot-web" /><span className="si-dot-web" /></div>
            </div>
            <span className="stat-num-web">{stats.docs}</span>
            <span className="stat-label-web">材料</span>
          </button>
        </div>
      </section>

      <section className="profile-section-web">
        <div className="profile-section-title">学习设置</div>
        <div className="profile-menu-group">
          <div className="profile-menu-item"><span className="profile-menu-label">学习语言</span><span className="profile-menu-value">{languageLabel}</span></div>
          <div className="profile-menu-item"><span className="profile-menu-label">学习动机</span><span className="profile-menu-value">{purposeLabel}</span></div>
          <div className="profile-menu-item"><span className="profile-menu-label">身份标签</span><span className="profile-menu-value">{ageLabel}</span></div>
          <div className="profile-menu-item"><span className="profile-menu-label">当前水平</span><span className="profile-menu-value">{levelLabel}</span></div>
        </div>
      </section>

      <section className="profile-section-web profile-section-web--last">
        <button className="logout-btn-web" onClick={logout} type="button">
          <SignOut size={18} />
          <span>{guestMode ? '退出访客模式' : '退出登录'}</span>
        </button>
      </section>
    </div>
  )
}