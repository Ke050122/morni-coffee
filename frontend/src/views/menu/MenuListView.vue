<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { getCategories, getMenuItems, deleteMenuItem } from '@/api/menu'
import type { Category, MenuItem } from '@/types'
import { useToast } from '@/composables/useToast'
import { Pagination } from '@/components/ui'

const router = useRouter()
const toast = useToast()

const categories = ref<Category[]>([])
const items = ref<MenuItem[]>([])
const total = ref(0)
const page = ref(1)
const size = ref(12)
const keyword = ref('')
const catId = ref<number | ''>('')
const loading = ref(false)

async function load() {
  loading.value = true
  try {
    const res = await getMenuItems({
      page: page.value,
      size: size.value,
      keyword: keyword.value.trim() || undefined,
      cat_id: catId.value === '' ? undefined : Number(catId.value),
    })
    items.value = res.items ?? []
    total.value = res.total
  } catch (e) {
    toast.error((e as Error).message)
  } finally {
    loading.value = false
  }
}

function search() {
  page.value = 1
  load()
}

function clear() {
  keyword.value = ''
  catId.value = ''
  page.value = 1
  load()
}

function changePage(p: number) {
  page.value = p
  load()
}

async function remove(item: MenuItem) {
  if (!confirm(`确定删除「${item.name}」？`)) return
  try {
    await deleteMenuItem(item.id)
    toast.success('已删除')
    if (items.value.length === 1 && page.value > 1) page.value--
    load()
  } catch (e) {
    toast.error((e as Error).message)
  }
}

onMounted(async () => {
  try {
    categories.value = await getCategories()
  } catch (e) {
    toast.error((e as Error).message)
  }
  await load()
})
</script>

<template>
  <div class="header">
    <h1>📋 菜单管理 <span>猫腻 MORNI COFFEE</span></h1>
    <button class="btn btn-success" @click="router.push('/menu/add')">➕ 新增菜单项</button>
  </div>

  <div class="toolbar">
    <div class="search-area">
      <form style="display: flex; gap: 10px" @submit.prevent="search">
        <input v-model="keyword" type="text" placeholder="搜索品名..." />
        <select v-model="catId">
          <option value="">全部分类</option>
          <option v-for="c in categories" :key="c.id" :value="c.id">{{ c.icon }} {{ c.name }}</option>
        </select>
        <button type="submit" class="btn btn-primary">🔍 搜索</button>
        <button v-if="keyword || catId !== ''" type="button" class="btn btn-outline" @click="clear">✕ 清除</button>
      </form>
    </div>
  </div>

  <div class="stats">🐱 共 {{ total }} 款饮品小食</div>

  <div class="table-wrap">
    <table>
      <thead>
        <tr>
          <th>ID</th><th>品名</th><th>分类</th><th>价格</th><th>状态</th><th>操作</th>
        </tr>
      </thead>
      <tbody>
        <tr v-if="loading"><td colspan="6" style="text-align: center; color: #b0a090">加载中...</td></tr>
        <tr v-else-if="!items.length"><td colspan="6" style="text-align: center; color: #b0a090">没有数据</td></tr>
        <template v-else>
          <tr v-for="item in items" :key="item.id">
            <td>{{ item.id }}</td>
            <td>
              <strong style="color: #3d2b1f">{{ item.name }}</strong>
              <span v-if="item.is_featured" class="featured-tag">★ 推荐</span>
            </td>
            <td><span class="category-tag">{{ item.category_icon }} {{ item.category }}</span></td>
            <td style="font-weight: 600; color: #b8835a">{{ item.price }}</td>
            <td>
              <span :class="['badge', item.is_available ? 'badge-success' : 'badge-danger']">
                {{ item.is_available ? '在售' : '下架' }}
              </span>
            </td>
            <td>
              <button class="btn btn-primary btn-sm" @click="router.push(`/menu/edit/${item.id}`)">编辑</button>
              <button class="btn btn-danger btn-sm" style="margin-left: 6px" @click="remove(item)">删除</button>
            </td>
          </tr>
        </template>
      </tbody>
    </table>
  </div>

  <Pagination :page="page" :total="total" :size="size" @change="changePage" />
</template>
