import { ref, computed } from 'vue'

const token = ref<string | null>(localStorage.getItem('admin_token'))
const isAuthenticated = computed(() => !!token.value)

export function useAdminStore() {
  // Restore token from localStorage if it exists but isn't in reactive state
  // This handles navigation scenarios where reactive state may need re-sync
  function restoreTokenFromStorage() {
    const storedToken = localStorage.getItem('admin_token')
    if (storedToken) {
      token.value = storedToken
    }
  }

  async function login(password: string) {
    const response = await fetch('http://localhost:8002/api/admin/login', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ password })
    })
    
    if (!response.ok) {
      throw new Error('Invalid password')
    }
    
    const data = await response.json()
    token.value = data.access_token
    localStorage.setItem('admin_token', data.access_token)
  }

  function logout() {
    token.value = null
    localStorage.removeItem('admin_token')
  }

  return {
    token,
    isAuthenticated,
    login,
    logout,
    restoreTokenFromStorage
  }
}
