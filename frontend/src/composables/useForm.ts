import { reactive, computed, type ComputedRef } from 'vue'

/** 单字段校验规则：按顺序执行，返回首个错误信息则失败 */
export interface FieldRule<T, K extends keyof T = keyof T> {
  required?: boolean
  requiredMessage?: string
  /** 自定义校验：返回错误信息表示失败，返回 undefined 表示通过 */
  validators?: Array<(value: T[K], model: T) => string | undefined>
}

export type FormSchema<T> = { [K in keyof T]?: FieldRule<T, K> }

export interface UseFormReturn<T> {
  errors: Partial<Record<keyof T, string>>
  hasErrors: ComputedRef<boolean>
  validate: () => boolean
  validateField: (key: keyof T) => boolean
  clearErrors: () => void
}

export function useForm<T extends Record<string, unknown>>(model: T, schema: FormSchema<T>): UseFormReturn<T> {
  const errors = reactive<Record<string, string>>({})

  function checkField(key: keyof T): string | undefined {
    const rule = schema[key]
    if (!rule) return undefined
    const value = model[key]
    const empty = value === null || value === undefined || (typeof value === 'string' && value.trim() === '')

    if (rule.required && empty) {
      return rule.requiredMessage ?? '此项为必填'
    }
    for (const fn of rule.validators ?? []) {
      // rule 与 key 编译期已配对，但 TS 无法跨索引精确收窄 value 类型
      const msg = (fn as (v: typeof value, m: T) => string | undefined)(value, model)
      if (msg) return msg
    }
    return undefined
  }

  function validateField(key: keyof T): boolean {
    const msg = checkField(key)
    if (msg) errors[key as string] = msg
    else delete errors[key as string]
    return !msg
  }

  function validate(): boolean {
    let ok = true
    for (const key of Object.keys(schema) as (keyof T)[]) {
      if (!validateField(key)) ok = false
    }
    return ok
  }

  function clearErrors() {
    for (const k of Object.keys(errors)) delete errors[k]
  }

  const hasErrors = computed(() => Object.keys(errors).length > 0)

  return { errors: errors as Partial<Record<keyof T, string>>, hasErrors, validate, validateField, clearErrors }
}
