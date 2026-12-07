import { describe, it, expect } from 'vitest'
import { reactive } from 'vue'
import { useForm, type FormSchema } from '@/composables/useForm'

type Model = { name: string; age: number; email: string }

function setup() {
  const model = reactive<Model>({ name: '', age: 0, email: '' })
  const schema: FormSchema<Model> = {
    name: { required: true, requiredMessage: '请填写姓名' },
    age: {
      validators: [(v: number) => (v <= 0 ? '年龄需大于 0' : undefined)],
    },
    email: {
      validators: [(v: string) => (v.includes('@') ? undefined : '邮箱格式不正确')],
    },
  }
  return { model, ...useForm(model, schema) }
}

describe('useForm', () => {
  it('required 空值报错，填值后通过', () => {
    const { model, errors, validateField } = setup()
    expect(validateField('name')).toBe(false)
    expect(errors.name).toBe('请填写姓名')
    model.name = '张三'
    expect(validateField('name')).toBe(true)
    expect(errors.name).toBeUndefined()
  })

  it('自定义 validator 生效', () => {
    const { model, errors, validateField } = setup()
    model.age = 0
    expect(validateField('age')).toBe(false)
    expect(errors.age).toBe('年龄需大于 0')
    model.age = 18
    expect(validateField('age')).toBe(true)
  })

  it('validate 一次性校验全部字段并汇总', () => {
    const { model, validate, errors } = setup()
    expect(validate()).toBe(false)
    expect(Object.keys(errors).sort()).toEqual(['age', 'email', 'name'])
    model.name = '张三'
    model.age = 20
    model.email = 'a@b.com'
    expect(validate()).toBe(true)
    expect(Object.keys(errors)).toHaveLength(0)
  })

  it('必填字段对纯空白字符串判空', () => {
    const { model, validateField } = setup()
    model.name = '   '
    expect(validateField('name')).toBe(false)
  })

  it('clearErrors 清空错误', () => {
    const { validate, clearErrors, errors } = setup()
    validate()
    expect(Object.keys(errors).length).toBeGreaterThan(0)
    clearErrors()
    expect(Object.keys(errors)).toHaveLength(0)
  })
})
