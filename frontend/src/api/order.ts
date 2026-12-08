import http from './http'
import type { Order, OrderPayloadItem, Paged, CustomerOrderResult } from '@/types'

const data = <T>(p: Promise<unknown>) => p as unknown as Promise<T>

export const getOrders = (params: { page?: number; size?: number; keyword?: string }) =>
  data<Paged<Order>>(http.get('/orders', { params }))

export const getOrder = (id: number) => data<Order>(http.get(`/orders/${id}`))

export interface CreateOrderPayload {
  member_name: string
  payment: string
  note: string
  items: OrderPayloadItem[]
}

export const createOrder = (payload: CreateOrderPayload) =>
  data<Order>(http.post('/orders', payload))

export const deleteOrder = (id: number) => data<null>(http.delete(`/orders/${id}`))

/** 顾客端自助下单（免登录） */
export const createCustomerOrder = (payload: CreateOrderPayload) =>
  data<CustomerOrderResult>(http.post('/public/orders', payload))
