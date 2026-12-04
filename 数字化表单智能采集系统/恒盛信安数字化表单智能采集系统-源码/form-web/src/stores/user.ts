import { defineStore } from 'pinia'
import { authApi } from '@/api'
import { REFRESH_KEY, TOKEN_KEY } from '@/utils/request'

// 用户这块状态说白了就三样东西：令牌、刷新令牌、用户信息
// 令牌同时存了一份在 localStorage，刷新页面还能认出谁来
interface UserState {
  token: string
  refreshToken: string
  user: Record<string, any> | null
}

export const useUserStore = defineStore('user', {
  state: (): UserState => ({
    token: localStorage.getItem(TOKEN_KEY) || '',
    refreshToken: localStorage.getItem(REFRESH_KEY) || '',
    // 用户信息刚进来是空的，等 loadMe 去拉
    user: null
  }),
  getters: {
    // 有没有令牌就算登录了，简单粗暴
    logged: (zhuangTai) => !!zhuangTai.token,

    // 权限和角色都从 user 里摘出来，没登录就给空数组
    // 之前直接访问 user.permissions 报错过，所以加了个可选链
    permissions: (zhuangTai): string[] => (zhuangTai.user?.permissions as string[]) ?? [],
    roles: (zhuangTai): string[] => (zhuangTai.user?.roles as string[]) ?? [],

    // 页面上显示的那个名字，中文名优先，没有就用用户名，再没有就写"用户"
    displayName: (zhuangTai) => String(zhuangTai.user?.realName || zhuangTai.user?.username || '用户')
  },
  actions: {
    async login(yongHuMing: string, miMa: string) {
      const jieGuo = await authApi.login(yongHuMing, miMa)

      // 登录成功后令牌先放内存，再往 localStorage 里也存一份
      // 两边都得存，缺一个刷新页面就掉登录
      this.token = jieGuo.accessToken
      this.refreshToken = jieGuo.refreshToken
      this.user = jieGuo.user as unknown as Record<string, any>
      localStorage.setItem(TOKEN_KEY, this.token)
      localStorage.setItem(REFRESH_KEY, this.refreshToken)
    },

    async loadMe() {
      // 没令牌就别白跑一趟了
      if (!this.token) return
      try {
        this.user = await authApi.me() as unknown as Record<string, any>
      } catch {
        // 拉用户信息失败八成是令牌失效了，干脆退出登录
        this.logout()
      }
    },

    hasPermission(daiMa?: string): boolean {
      // 没传权限码就是不看权限，直接放行
      if (!daiMa) return true

      const quanXianLieBiao = this.permissions

      // 先看有没有万能的星号
      if (quanXianLieBiao.includes('*')) return true

      // 再看有没有一模一样的
      if (quanXianLieBiao.includes(daiMa)) return true

      // 最后看通配符，比如 form:* 能不能管 form:edit
      // 把最后那个星号去掉再比前缀就行
      const fuHeTongPei = quanXianLieBiao.some((geQuanXian) =>
        geQuanXian.endsWith(':*') && daiMa.startsWith(geQuanXian.slice(0, -1)))
      return fuHeTongPei
    },

    logout() {
      // 内存里的清掉，localStorage 里的也得清，不然下次进来还是登录状态
      this.token = ''
      this.refreshToken = ''
      this.user = null
      localStorage.removeItem(TOKEN_KEY)
      localStorage.removeItem(REFRESH_KEY)
    }
  }
})
