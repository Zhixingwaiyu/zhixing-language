export const languageLabelMap = {
  Spanish: '西语',
  French: '法语',
  Russian: '俄语',
  English: '英语',
  Japanese: '日语',
  Korean: '韩语'
}

export const languageCodeMap = {
  
    'spanish': 'spanish',
    'Spanish': 'spanish',
    'english': 'english',
    'English': 'english',
    'french': 'french',
    'French': 'french',
    'russian': 'russian',
    'Russian': 'russian',
  
}

export function formatRelativeTime(timestamp) {
  if (!timestamp) {
    return '刚刚'
  }
  const diff = Math.max(0, Math.floor(Date.now() / 1000) - Number(timestamp))
  if (diff < 3600) {
    return `${Math.max(1, Math.floor(diff / 60))} 分钟前`
  }
  if (diff < 86400) {
    return `${Math.floor(diff / 3600)} 小时前`
  }
  if (diff < 172800) {
    return '昨天'
  }
  return `${Math.floor(diff / 86400)} 天前`
}

export function mapDoc(doc) {
  const language = languageLabelMap[doc.target_language] || doc.target_language || '外语'
  const pageCount = doc.text_length ? Math.max(1, Math.ceil(doc.text_length / 500)) : 1

  return {
    id: doc.id,
    title: doc.title || 'Untitled',
    language,
    languageCode: languageCodeMap[doc.target_language] || 'spanish',
    pageCount,
    sourceType: doc.source_type || 'file',
    updatedAt: formatRelativeTime(doc.create_time),
    progressPercent: 0,
    createTime: doc.create_time || 0
  }
}

export function mapBookmark(bookmark) {
  const category = bookmark.item_type === 'sentence' ? 'sentence' : 'word'
  return {
    id: bookmark.id,
    category,
    title: bookmark.content,
    content: bookmark.analysis || bookmark.note || bookmark.sentence || '',
    sentence: bookmark.sentence || '',
    source: bookmark.doc_id ? `文档 #${bookmark.doc_id}` : '语笺',
    tags: bookmark.language ? [bookmark.language.toUpperCase()] : [],
    savedAt: formatRelativeTime(bookmark.create_time),
    language: bookmark.language || 'en',
    note: bookmark.note || '',
    analysis: bookmark.analysis || ''
  }
}