import http from './http'
import type { Category, MenuItem, OrderableMenu, Paged } from '@/types'

// 说明：http 拦截器已把响应解包为 data，这里用泛型断言拿到真实数据类型
const data = <T>(p: Promise<unknown>) => p as unknown as Promise<T>

export const getCategories = () => data<Category[]>(http.get('/categories'))

export const getMenuItems = (params: { page?: number; size?: number; keyword?: string; cat_id?: number }) =>
  data<Paged<MenuItem>>(http.get('/menu/items', { params }))

export const getMenuItem = (id: number) => data<MenuItem>(http.get(`/menu/items/${id}`))

export const createMenuItem = (payload: Partial<MenuItem>) =>
  data<MenuItem>(http.post('/menu/items', payload))

export const updateMenuItem = (id: number, payload: Partial<MenuItem>) =>
  data<MenuItem>(http.put(`/menu/items/${id}`, payload))

export const deleteMenuItem = (id: number) => data<null>(http.delete(`/menu/items/${id}`))

export const getOrderableMenu = () => data<OrderableMenu>(http.get('/menu/orderable'))

/** 顾客端公开菜单（免登录） */
export const getPublicMenu = () => data<OrderableMenu>(http.get('/public/menu'))
