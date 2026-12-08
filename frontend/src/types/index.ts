export interface Category {
  id: number
  name: string
  icon: string
  sort_order: number
}

export interface MenuItem {
  id: number
  name: string
  category_id: number | null
  category: string | null
  category_icon: string
  price: string
  description: string
  is_featured: boolean
  is_available: boolean
}

export interface CustomOption {
  id: number
  type: 'sweetness' | 'temp' | 'add_on' | string
  label: string
  price: number
}

export interface OrderItem {
  id: number
  item_name: string
  quantity: number
  unit_price: number
  sweetness: string
  temperature: string
  add_ons: string
  subtotal: number
}

export interface Order {
  id: number
  order_no: string
  member_name: string
  total_price: number
  discount: number
  final_price: number
  payment: string
  note: string
  source?: 'staff' | 'customer' | string
  created_at: string
  items?: OrderItem[]
}

/** 顾客端下单结果（精简字段） */
export interface CustomerOrderResult {
  order_no: string
  member_name: string
  final_price: number
  payment: string
  created_at: string
  items: { item_name: string; quantity: number; subtotal: number }[]
}

export interface OrderableMenu {
  groups: { category: Category; items: MenuItem[] }[]
  sweetness: CustomOption[]
  temp: CustomOption[]
  add_ons: CustomOption[]
}

export interface Dashboard {
  today_orders: number
  today_revenue: number
  total_orders: number
  total_revenue: number
  item_count: number
  member_count: number
  top_items: { name: string; qty: number; revenue: number }[]
}

export interface TrendPoint {
  date: string
  orders: number
  revenue: number
}

export interface CategorySales {
  name: string
  qty: number
}

export interface HourlySales {
  hour: number
  orders: number
}

export interface DashboardCharts {
  days: number
  trend: TrendPoint[]
  category: CategorySales[]
  hourly: HourlySales[]
  top_items: { name: string; qty: number; revenue: number }[]
}

export interface Paged<T> {
  items?: T[]
  orders?: T[]
  total: number
  page: number
  size: number
}

export interface LoginResult {
  token: string
  username: string
  real_name: string
}

/** 下单时购物车条目的载荷 */
export interface OrderPayloadItem {
  item_id: number
  qty: number
  sweetness: string
  temp: string
  add_on: string
}
