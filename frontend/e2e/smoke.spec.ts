import { test, expect } from '@playwright/test'

// 依赖：后端运行在 http://127.0.0.1:5001（admin / 123456），前端由 webServer 拉起

async function login(page) {
  await page.goto('/login')
  await page.fill('#username', 'admin')
  await page.fill('#password', '123456')
  await page.click('button[type="submit"]')
  await expect(page).toHaveURL(/\/dashboard/)
}

test('未登录访问后台被守卫重定向到登录页', async ({ page }) => {
  await page.goto('/dashboard')
  await expect(page).toHaveURL(/\/login/)
})

test('登录后看板渲染统计卡片与四张图表', async ({ page }) => {
  await login(page)
  // 统计卡片
  await expect(page.getByText('今日订单')).toBeVisible()
  // ECharts 渲染为 canvas，至少 4 个
  const canvases = page.locator('.chart-box canvas')
  await expect(canvases).toHaveCount(4)
  // 四个图表标题
  for (const title of ['近 30 天销量趋势', '分类销量占比', '热销单品 Top 10', '时段订单分布']) {
    await expect(page.getByText(title)).toBeVisible()
  }
})

test('菜单列表可打开新增表单并触发前端校验', async ({ page }) => {
  await login(page)
  await page.goto('/menu/add')
  await page.getByRole('button', { name: /提 交 保 存/ }).click()
  await expect(page.getByText('请填写品名')).toBeVisible()
  await expect(page.getByText('请选择分类')).toBeVisible()
})

test('点单流程：加购 → 下单 → 订单详情', async ({ page }) => {
  await login(page)
  await page.goto('/order/add')
  // 选两个商品
  const cards = page.locator('.menu-card')
  await cards.nth(0).click()
  await cards.nth(1).click()
  await expect(page.locator('.cart-item')).toHaveCount(2)
  // 提交
  await page.getByRole('button', { name: /提交订单/ }).click()
  await expect(page).toHaveURL(/\/order\/\d+/)
  await expect(page.getByText('商品明细')).toBeVisible()
})
