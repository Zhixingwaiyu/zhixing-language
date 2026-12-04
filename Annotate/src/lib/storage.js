const TOKEN_KEY = 'annotate.web.token'
const REFRESH_KEY = 'annotate.web.refresh'
const PROFILE_KEY = 'annotate.web.onboarding'
const GUEST_KEY = 'annotate.web.guest-mode'

export function getAccessToken() {
  return localStorage.getItem(TOKEN_KEY) || ''
}

export function getRefreshToken() {
  return localStorage.getItem(REFRESH_KEY) || ''
}

export function saveTokens(accessToken, refreshToken) {
  if (accessToken) {
    localStorage.setItem(TOKEN_KEY, accessToken)
  }
  if (refreshToken) {
    localStorage.setItem(REFRESH_KEY, refreshToken)
  }
}

export function clearTokens() {
  localStorage.removeItem(TOKEN_KEY)
  localStorage.removeItem(REFRESH_KEY)
}

export function isGuestMode() {
  return localStorage.getItem(GUEST_KEY) === 'true'
}

export function setGuestMode(enabled) {
  if (enabled) {
    localStorage.setItem(GUEST_KEY, 'true')
    return
  }
  localStorage.removeItem(GUEST_KEY)
}

export function getOnboardingProfile() {
  const raw = localStorage.getItem(PROFILE_KEY)
  if (!raw) {
    return null
  }
  try {
    return JSON.parse(raw)
  } catch {
    return null
  }
}

export function saveOnboardingProfile(profile) {
  localStorage.setItem(PROFILE_KEY, JSON.stringify(profile))
}