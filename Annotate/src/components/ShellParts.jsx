import { CircleNotch, MagnifyingGlass, Plus } from '@phosphor-icons/react'

export function PageHeader({ eyebrow, title, description, actions }) {
  return (
    <header className="page-header">
      <div>
        {eyebrow ? <div className="eyebrow">{eyebrow}</div> : null}
        <h1>{title}</h1>
        {description ? <p>{description}</p> : null}
      </div>
      {actions ? <div className="page-header__actions">{actions}</div> : null}
    </header>
  )
}

export function SectionCard({ className = '', children }) {
  return <section className={`section-card ${className}`.trim()}>{children}</section>
}

export function LoadingBlock({ label = '加载中...' }) {
  return (
    <div className="loading-block">
      <CircleNotch className="spin" size={22} />
      <span>{label}</span>
    </div>
  )
}

export function EmptyBlock({ title, hint, action }) {
  return (
    <div className="empty-block">
      <div className="empty-block__title">{title}</div>
      {hint ? <div className="empty-block__hint">{hint}</div> : null}
      {action}
    </div>
  )
}

export function SearchInput({ value, onChange, placeholder = '搜索' }) {
  return (
    <label className="search-input">
      <MagnifyingGlass size={18} />
      <input value={value} onChange={(event) => onChange(event.target.value)} placeholder={placeholder} />
    </label>
  )
}

export function ActionButton({ children, onClick, tone = 'primary', type = 'button', disabled = false }) {
  const className = tone === 'ghost' ? 'button button--ghost' : tone === 'soft' ? 'button button--soft' : 'button'
  return (
    <button className={className} onClick={onClick} type={type} disabled={disabled}>
      {children}
    </button>
  )
}

export function UploadFab({ onClick }) {
  return (
    <button className="upload-fab" onClick={onClick} type="button" aria-label="上传材料">
      <Plus size={26} weight="bold" />
    </button>
  )
}