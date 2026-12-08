<script setup lang="ts">
import { watch, onBeforeUnmount } from 'vue'

const props = withDefaults(
  defineProps<{
    title?: string
    maxWidth?: string
  }>(),
  { title: '', maxWidth: '420px' },
)

const open = defineModel<boolean>('open', { default: false })

function close() {
  open.value = false
}

function onKey(e: KeyboardEvent) {
  if (e.key === 'Escape') close()
}

// 打开时锁滚动 + 监听 Esc
watch(
  open,
  (v) => {
    if (v) {
      document.body.style.overflow = 'hidden'
      window.addEventListener('keydown', onKey)
    } else {
      document.body.style.overflow = ''
      window.removeEventListener('keydown', onKey)
    }
  },
  { immediate: true },
)

onBeforeUnmount(() => {
  document.body.style.overflow = ''
  window.removeEventListener('keydown', onKey)
})
</script>

<template>
  <Teleport to="body">
    <Transition name="modal">
      <div v-if="open" class="modal-mask" @click.self="close">
        <div class="modal-card" :style="{ maxWidth }" role="dialog" aria-modal="true">
          <header class="modal-head">
            <h3>{{ title }}</h3>
            <button class="modal-close" type="button" aria-label="关闭" @click="close">✕</button>
          </header>
          <div class="modal-body">
            <slot />
          </div>
          <footer v-if="$slots.footer" class="modal-foot">
            <slot name="footer" />
          </footer>
        </div>
      </div>
    </Transition>
  </Teleport>
</template>

<style scoped>
.modal-mask {
  position: fixed;
  inset: 0;
  background: rgba(44, 24, 16, 0.5);
  backdrop-filter: blur(2px);
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 20px;
  z-index: 1000;
}
.modal-card {
  width: 100%;
  background: #fff;
  border-radius: 18px;
  box-shadow: 0 18px 60px rgba(44, 24, 16, 0.35);
  display: flex;
  flex-direction: column;
  max-height: 90vh;
  overflow: hidden;
}
.modal-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 16px 20px;
  border-bottom: 1.5px solid #f0ebe4;
}
.modal-head h3 {
  font-size: 17px;
  font-weight: 700;
  color: #3d2b1f;
}
.modal-close {
  background: none;
  border: none;
  font-size: 18px;
  line-height: 1;
  color: #b0a090;
  cursor: pointer;
  padding: 4px;
  border-radius: 8px;
  transition: 0.2s;
}
.modal-close:hover { background: #f5ede4; color: #5c4033; }
.modal-body { padding: 18px 20px; overflow-y: auto; }
.modal-foot {
  padding: 14px 20px;
  border-top: 1.5px solid #f0ebe4;
  display: flex;
  gap: 10px;
}
.modal-foot :deep(.btn) { flex: 1; justify-content: center; }

/* 过渡动画 */
.modal-enter-active, .modal-leave-active { transition: opacity 0.2s ease; }
.modal-enter-from, .modal-leave-to { opacity: 0; }
.modal-enter-active .modal-card, .modal-leave-active .modal-card { transition: transform 0.24s ease; }
.modal-enter-from .modal-card, .modal-leave-to .modal-card { transform: translateY(16px) scale(0.97); }

@media (max-width: 600px) {
  .modal-mask { align-items: flex-end; padding: 0; }
  .modal-card { border-radius: 18px 18px 0 0; max-height: 88vh; }
}
</style>
