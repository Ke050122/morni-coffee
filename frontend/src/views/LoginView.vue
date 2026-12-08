<script setup lang="ts">
import { ref } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { useToast } from '@/composables/useToast'

const router = useRouter()
const route = useRoute()
const auth = useAuthStore()
const toast = useToast()

const username = ref('')
const password = ref('')
const error = ref('')
const loading = ref(false)

async function submit() {
  error.value = ''
  if (!username.value.trim()) { error.value = '请输入账号'; return }
  if (!password.value.trim()) { error.value = '请输入密码'; return }
  loading.value = true
  try {
    await auth.login(username.value.trim(), password.value.trim())
    toast.success('登录成功')
    const redirect = (route.query.redirect as string) || '/dashboard'
    router.push(redirect)
  } catch (e) {
    error.value = (e as Error).message || '登录失败'
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <div class="login-page">
    <div class="login-card">
      <div class="login-left">
        <div class="login-brand-icon">🐱</div>
        <h1 class="login-brand-title">猫腻 MORNI</h1>
        <p class="login-brand-sub">COFFEE</p>
        <p class="login-brand-desc">每一杯都有猫腻<br />Every cup has a story</p>
      </div>
      <div class="login-right">
        <h2 class="form-title">管理员登录</h2>
        <form novalidate @submit.prevent="submit">
          <div class="form-group">
            <label for="username">账号</label>
            <input
              id="username"
              v-model="username"
              type="text"
              class="form-input"
              placeholder="请输入账号"
              autocomplete="off"
              @input="error = ''"
            />
          </div>
          <div class="form-group">
            <label for="password">密码</label>
            <input
              id="password"
              v-model="password"
              type="password"
              class="form-input"
              placeholder="请输入密码"
              autocomplete="off"
              @input="error = ''"
            />
          </div>
          <div class="error-message">{{ error }}</div>
          <button type="submit" class="login-btn" :disabled="loading">
            {{ loading ? '登录中...' : '登 录' }}
          </button>
        </form>
        <RouterLink to="/shop" class="to-shop">☕ 我要点单（顾客入口）→</RouterLink>
      </div>
    </div>
  </div>
</template>

<style scoped>
.login-right .login-btn:disabled { opacity: 0.7; cursor: not-allowed; }
.to-shop {
  display: block;
  text-align: center;
  margin-top: 18px;
  font-size: 13px;
  color: #b8835a;
  text-decoration: none;
  transition: 0.2s;
}
.to-shop:hover { color: #8a5a36; }
</style>
