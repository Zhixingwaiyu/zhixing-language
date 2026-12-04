import { createContext, useContext, useEffect, useState } from 'react'
import { api } from '../lib/api'
import { clearTokens, getAccessToken, getOnboardingProfile, isGuestMode, saveOnboardingProfile, setGuestMode } from '../lib/storage'

const AppContext = createContext(null)

export function AppProvider({ children }) {
  const [user, setUser] = useState(null)
  const [booting, setBooting] = useState(true)
  const [onboardingProfile, setOnboardingProfile] = useState(getOnboardingProfile())
  const [guestMode, setGuestModeState] = useState(isGuestMode())

  useEffect(() => {
    const token = getAccessToken()
    if (!token) {
      if (isGuestMode()) {
        setUser({ id: 'guest', username: 'Voyager', email: '', isGuest: true })
      }
      setBooting(false)
      return
    }

    api.getMe()
      .then((profile) => setUser(profile))
      .catch(() => {
        clearTokens()
        if (isGuestMode()) {
          setUser({ id: 'guest', username: 'Voyager', email: '', isGuest: true })
          return
        }
        setUser(null)
      })
      .finally(() => setBooting(false))
  }, [])

  const value = {
    user,
    setUser,
    booting,
    isAuthenticated: Boolean(user),
    guestMode,
    onboardingProfile,
    async hydrateUser() {
      const profile = await api.getMe()
      setGuestMode(false)
      setGuestModeState(false)
      setUser(profile)
      return profile
    },
    resetAuth() {
      clearTokens()
      setGuestMode(false)
      setGuestModeState(false)
      setUser(null)
    },
    enterGuestMode() {
      setGuestMode(true)
      setGuestModeState(true)
      setUser({ id: 'guest', username: 'Voyager', email: '', isGuest: true })
    },
    saveOnboarding(profile) {
      saveOnboardingProfile(profile)
      setOnboardingProfile(profile)
    }
  }

  return <AppContext.Provider value={value}>{children}</AppContext.Provider>
}

export function useApp() {
  const context = useContext(AppContext)
  if (!context) {
    throw new Error('useApp must be used within AppProvider')
  }
  return context
}