<script setup lang="ts">
import { useToast, type Toast } from '@/composables/useToast'

withDefaults(defineProps<{ items?: Toast[] }>(), {})

const { toasts } = useToast()
</script>

<template>
  <div class="toast-stack" aria-live="polite">
    <div
      v-for="t in items ?? toasts"
      :key="t.id"
      class="toast"
      :class="`toast-${t.type}`"
      role="status"
    >
      {{ t.message }}
    </div>
  </div>
</template>
