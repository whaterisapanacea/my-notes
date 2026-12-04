import axios, { type AxiosRequestConfig, type InternalAxiosRequestConfig } from 'axios'

// 接口地址这事儿我踩过坑，最早直接写死 /api/v1，结果换环境改了一堆地方
// 后来学乖了，从环境变量里读，读不到就用 /api/v1 兜着
const baseURL = import.meta.env.VITE_API_BASE || '/api/v1'

// 这俩 key 是往 localStorage 里放 token 用的
// 名字千万别动，好几个地方都照着这个名字读呢
export const TOKEN_KEY = 'form.accessToken'
export const REFRESH_KEY = 'form.refreshToken'

export interface ApiClient {
  get<T = any>(url: string, config?: AxiosRequestConfig): Promise<T>
  delete<T = any>(url: string, config?: AxiosRequestConfig): Promise<T>
  post<T = any>(url: string, data?: unknown, config?: AxiosRequestConfig): Promise<T>
  put<T = any>(url: string, data?: unknown, config?: AxiosRequestConfig): Promise<T>
}

const instance = axios.create({ baseURL, timeout: 20000 })

// 请求发出去之前，先把令牌塞进请求头
// 不塞的话后端直接不认，别问我怎么知道的，调试了半天
instance.interceptors.request.use((peiZhi: InternalAxiosRequestConfig) => {
  const lingPai = localStorage.getItem(TOKEN_KEY)
  if (lingPai) {
    peiZhi.headers.Authorization = `Bearer ${lingPai}`
  }
  return peiZhi
})

// 刷新令牌的时候得加个标记，不然几个请求同时 401 会同时去刷新，乱成一锅粥
// 这个标记就管这一件事
let zhengZaiShuaXin = false

instance.interceptors.response.use(
  (xiangYing) => {
    // 后端返回的是包了一层的结构，code 不是 0 就说明出错了，直接扔出去给上层处理
    const neiRong = xiangYing.data
    if (neiRong && typeof neiRong === 'object' && 'code' in neiRong && neiRong.code !== 0) {
      return Promise.reject(neiRong)
    }

    // 正常的话把 data 那层剥掉，用起来省事点
    // 之前每个页面都要 res.data.data，写着累
    if (neiRong && typeof neiRong === 'object' && 'data' in neiRong) {
      return neiRong.data
    }
    return neiRong
  },
  async (cuoWu) => {
    const zhuangTaiMa = cuoWu?.response?.status

    // 原始请求配置留着，刷新完令牌还得拿它重发一次
    const yuanShiQingQiu = cuoWu?.config as (InternalAxiosRequestConfig & { _retry?: boolean }) | undefined

    // 401 说明令牌过期了，这时候先试试刷新
    // 登录接口自己别刷新，不然会套娃
    if (zhuangTaiMa === 401 && yuanShiQingQiu && !yuanShiQingQiu._retry && !yuanShiQingQiu.url?.includes('/auth/')) {
      yuanShiQingQiu._retry = true

      if (!zhengZaiShuaXin) {
        zhengZaiShuaXin = true
        try {
          const shuaXinLingPai = localStorage.getItem(REFRESH_KEY)
          if (shuaXinLingPai) {
            // 刷新接口要单独调 axios，用 instance 会又走一遍拦截器，死循环
            const xinXiangYing = await axios.post(`${baseURL}/auth/refresh`, null,
              { headers: { 'X-Refresh-Token': shuaXinLingPai } })
            const xinNeiRong = (xinXiangYing.data as { data?: { accessToken: string; refreshToken: string } }).data
            if (xinNeiRong?.accessToken) {
              localStorage.setItem(TOKEN_KEY, xinNeiRong.accessToken)
              localStorage.setItem(REFRESH_KEY, xinNeiRong.refreshToken)
            }
          }
        } finally {
          // 不管成功失败都得把标记放回去，不然以后再过期就没法刷新了
          zhengZaiShuaXin = false
        }
      }

      const xinLingPai = localStorage.getItem(TOKEN_KEY)
      if (xinLingPai) {
        yuanShiQingQiu.headers.Authorization = `Bearer ${xinLingPai}`
      }
      return instance(yuanShiQingQiu)
    }

    // 刷新也救不回来的 401，就把本地存的令牌清掉，让人重新登录
    if (zhuangTaiMa === 401) {
      localStorage.removeItem(TOKEN_KEY)
      localStorage.removeItem(REFRESH_KEY)
    }

    return Promise.reject(cuoWu?.response?.data ?? cuoWu)
  }
)

export default instance as unknown as ApiClient
