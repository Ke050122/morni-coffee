import http from './http'
import type { Dashboard, DashboardCharts, LoginResult } from '@/types'

const data = <T>(p: Promise<unknown>) => p as unknown as Promise<T>

export const login = (username: string, password: string) =>
  data<LoginResult>(http.post('/login', { username, password }))

export const getMe = () => data<{ username: string; real_name: string }>(http.get('/me'))

export const getDashboard = () => data<Dashboard>(http.get('/dashboard'))

export const getDashboardCharts = (days = 30) =>
  data<DashboardCharts>(http.get('/dashboard/charts', { params: { days } }))
