import { ref, computed } from 'vue'
import { adminLogin, ApiError, ADMIN_TOKEN_KEY } from '../services/api'

const token = ref<string | null>(localStorage.getItem(ADMIN_TOKEN_KEY))
const isAuthenticated = computed(() => !!token.value && !isTokenExpired(token.value))

// Reads the JWT "exp" claim only to skip a doomed request; the backend still verifies the token.
function isTokenExpired(value: string): boolean {
  try {
    const payload = JSON.parse(atob(value.split('.')[1].replace(/-/g, '+').replace(/_/g, '/')))
    return typeof payload.exp !== 'number' || payload.exp * 1000 <= Date.now()
  } catch {
    return true
  }
}

export function useAdminStore() {
  // Restore token from localStorage if it exists but isn't in reactive state
  // This handles navigation scenarios where reactive state may need re-sync
  function restoreTokenFromStorage() {
    const storedToken = localStorage.getItem(ADMIN_TOKEN_KEY)
    if (storedToken && isTokenExpired(storedToken)) {
      logout()
    } else if (storedToken) {
      token.value = storedToken
    }
  }

  async function login(password: string) {
    try {
      const data = await adminLogin(password)
      token.value = data.access_token
      localStorage.setItem(ADMIN_TOKEN_KEY, data.access_token)
    } catch (err) {
      throw new Error(err instanceof ApiError && err.status === 401 ? 'Invalid password' : 'Unable to reach the server. Please try again.')
    }
  }

  function logout() {
    token.value = null
    localStorage.removeItem(ADMIN_TOKEN_KEY)
  }

  return {
    token,
    isAuthenticated,
    login,
    logout,
    restoreTokenFromStorage
  }
}
