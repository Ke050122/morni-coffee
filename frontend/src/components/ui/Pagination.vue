<script setup lang="ts">
import { computed } from 'vue'

const props = defineProps<{
  page: number
  total: number
  size: number
}>()

const emit = defineEmits<{ (e: 'change', page: number): void }>()

const totalPages = computed(() => Math.max(1, Math.ceil(props.total / props.size)))
const canPrev = computed(() => props.page > 1)
const canNext = computed(() => props.page < totalPages.value)

function go(p: number) {
  if (p >= 1 && p <= totalPages.value && p !== props.page) emit('change', p)
}
</script>

<template>
  <div class="page-box">
    <a :class="{ disabled: !canPrev }" @click="go(page - 1)">← 上一页</a>
    <span>第 {{ page }} 页 / 共 {{ totalPages }} 页</span>
    <a :class="{ disabled: !canNext }" @click="go(page + 1)">下一页 →</a>
  </div>
</template>
