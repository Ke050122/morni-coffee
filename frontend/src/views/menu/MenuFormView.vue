<script setup lang="ts">
import { ref, computed, onMounted, reactive } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { getCategories, getMenuItem, createMenuItem, updateMenuItem } from '@/api/menu'
import type { Category } from '@/types'
import { useToast } from '@/composables/useToast'
import { useForm, type FormSchema } from '@/composables/useForm'

const route = useRoute()
const router = useRouter()
const toast = useToast()

const editId = computed(() => (route.params.id ? Number(route.params.id) : null))
const isEdit = computed(() => editId.value !== null)

const categories = ref<Category[]>([])
const form = reactive({
  name: '',
  category_id: null as number | null,
  price: '',
  description: '',
  is_featured: false,
  is_available: true,
})
const submitting = ref(false)

const schema: FormSchema<typeof form> = {
  name: { required: true, requiredMessage: '请填写品名' },
  category_id: { required: true, requiredMessage: '请选择分类' },
  price: { required: true, requiredMessage: '请填写价格' },
}
const { errors, validate, validateField } = useForm(form, schema)

onMounted(async () => {
  try {
    categories.value = await getCategories()
    if (isEdit.value) {
      const it = await getMenuItem(editId.value!)
      form.name = it.name
      form.category_id = it.category_id
      form.price = it.price
      form.description = it.description
      form.is_featured = it.is_featured
      form.is_available = it.is_available
    }
  } catch (e) {
    toast.error((e as Error).message)
  }
})

async function submit() {
  if (!validate()) return
  submitting.value = true
  try {
    const payload = { ...form, name: form.name.trim(), price: form.price.trim() }
    if (isEdit.value) {
      await updateMenuItem(editId.value!, payload)
      toast.success('保存成功')
    } else {
      await createMenuItem(payload)
      toast.success('创建成功')
    }
    router.push('/menu')
  } catch (e) {
    toast.error((e as Error).message)
  } finally {
    submitting.value = false
  }
}
</script>

<template>
  <div class="form-card">
    <h2>☕ {{ isEdit ? '编辑菜单项' : '新增菜单项' }} <span>猫腻 MORNI COFFEE</span></h2>
    <form @submit.prevent="submit">
      <div class="item">
        <label>品名：</label>
        <input
          v-model="form.name"
          type="text"
          placeholder="例：枫伴青（冰/热）"
          :class="{ invalid: errors.name }"
          @input="validateField('name')"
        />
        <div v-if="errors.name" class="field-error">{{ errors.name }}</div>
      </div>
      <div class="item">
        <label>分类：</label>
        <select
          v-model.number="form.category_id"
          :class="{ invalid: errors.category_id }"
          @change="validateField('category_id')"
        >
          <option :value="null" disabled>请选择分类</option>
          <option v-for="c in categories" :key="c.id" :value="c.id">{{ c.icon }} {{ c.name }}</option>
        </select>
        <div v-if="errors.category_id" class="field-error">{{ errors.category_id }}</div>
      </div>
      <div class="item">
        <label>价格：</label>
        <input
          v-model="form.price"
          type="text"
          placeholder="例：M 15 / L 18"
          :class="{ invalid: errors.price }"
          @input="validateField('price')"
        />
        <div v-if="errors.price" class="field-error">{{ errors.price }}</div>
      </div>
      <div class="item">
        <label>描述：</label>
        <textarea v-model="form.description" placeholder="简短介绍..."></textarea>
      </div>
      <div class="item">
        <input id="is_featured" v-model="form.is_featured" type="checkbox" />
        <label for="is_featured" class="inline-label">设为推荐</label>
        <template v-if="isEdit">
          &nbsp;&nbsp;
          <input id="is_available" v-model="form.is_available" type="checkbox" />
          <label for="is_available" class="inline-label">在售中</label>
        </template>
      </div>
      <button class="submit-btn" type="submit" :disabled="submitting">
        {{ submitting ? '提交中...' : (isEdit ? '保 存 修 改' : '提 交 保 存') }}
      </button>
    </form>
    <RouterLink to="/menu" class="back-link">← 返回菜单列表</RouterLink>
  </div>
</template>
