import { reactive } from 'vue'

export interface Toast {
  id: number
  type: 'success' | 'error' | 'info'
  message: string
}

const state = reactive<{ toasts: Toast[] }>({ toasts: [] })
let seq = 0

export function useToast() {
  function show(message: string, type: Toast['type'] = 'info', duration = 2600) {
    const id = seq++
    state.toasts.push({ id, type, message })
    setTimeout(() => {
      const idx = state.toasts.findIndex((t) => t.id === id)
      if (idx !== -1) state.toasts.splice(idx, 1)
    }, duration)
  }
  return {
    toasts: state.toasts,
    success: (m: string) => show(m, 'success'),
    error: (m: string) => show(m, 'error'),
    info: (m: string) => show(m, 'info'),
  }
}
