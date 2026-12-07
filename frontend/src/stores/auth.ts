import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { login as loginApi } from '@/api/auth'

export const useAuthStore = defineStore('auth', () => {
  const token = ref<string>(localStorage.getItem('morni_token') || '')
  const username = ref<string>(localStorage.getItem('morni_username') || '')
  const realName = ref<string>(localStorage.getItem('morni_realname') || '')

  const isLoggedIn = computed(() => !!token.value)

  async function login(u: string, p: string) {
    const res = await loginApi(u, p)
    token.value = res.token
    username.value = res.username
    realName.value = res.real_name
    localStorage.setItem('morni_token', res.token)
    localStorage.setItem('morni_username', res.username)
    localStorage.setItem('morni_realname', res.real_name)
  }

  function logout() {
    token.value = ''
    username.value = ''
    realName.value = ''
    localStorage.removeItem('morni_token')
    localStorage.removeItem('morni_username')
    localStorage.removeItem('morni_realname')
  }

  return { token, username, realName, isLoggedIn, login, logout }
})
