import request from '@/utils/request'

// 后端分页返回的格式，四样东西：第几页、每页多少、总数、当前页的数据
// 每个列表接口都包成这样，前端表格直接照着取
export interface PageResult<T> { page: number; size: number; total: number; records: T[] }

// 登录注册这一摊
// 注意返回的字段是 accessToken / refreshToken，后端给的就是这名，别改
export const authApi = {
  login: (yongHuMing: string, miMa: string) =>
    request.post('/auth/login', { username: yongHuMing, password: miMa }) as Promise<{
      accessToken: string
      refreshToken: string
      user: { realName: string; username: string; permissions: string[]; roles: string[] }
    }>,
  me: () => request.get('/auth/me'),
  logout: () => request.post('/auth/logout')
}

// 表单相关的接口最多，增删改查、发布暂停、版本权限分享链接都在这儿
// 路径里的 id 都是表单 id，别跟提交 id 搞混了，我刚接手时就搞错过
export const formApi = {
  list: (canShu: Record<string, unknown>) =>
    request.get('/forms', { params: canShu }) as Promise<PageResult<Record<string, any>>>,
  detail: (id: number) => request.get(`/forms/${id}`) as Promise<Record<string, any>>,
  create: (shuJu: unknown) => request.post('/forms', shuJu) as Promise<Record<string, any>>,
  update: (id: number, shuJu: unknown) => request.put(`/forms/${id}`, shuJu),
  remove: (id: number) => request.delete(`/forms/${id}`),
  duplicate: (id: number) => request.post(`/forms/${id}/duplicate`),
  schema: (id: number) => request.get(`/forms/${id}/schema`) as Promise<{
    revision: number; schema: Record<string, any>; versionNo: number
  }>,
  saveSchema: (id: number, shuJu: unknown) =>
    request.put(`/forms/${id}/schema`, shuJu) as Promise<{ revision: number }>,
  validate: (id: number) =>
    request.post(`/forms/${id}/validate`) as Promise<{ valid: boolean; errors: { path: string; message: string }[] }>,
  publish: (id: number, shuJu: unknown) => request.post(`/forms/${id}/publish`, shuJu),
  pause: (id: number) => request.post(`/forms/${id}/pause`),
  resume: (id: number) => request.post(`/forms/${id}/resume`),
  versions: (id: number) => request.get(`/forms/${id}/versions`) as Promise<Record<string, any>[]>,
  permissions: (id: number) => request.get(`/forms/${id}/permissions`),
  savePermissions: (id: number, shuJu: unknown) => request.put(`/forms/${id}/permissions`, shuJu),
  links: (id: number) => request.get(`/forms/${id}/share-links`) as Promise<Record<string, any>[]>,
  createLink: (id: number, shuJu: unknown) =>
    request.post(`/forms/${id}/share-links`, shuJu) as Promise<Record<string, any>>,
  deleteLink: (id: number, linkId: number) => request.delete(`/forms/${id}/share-links/${linkId}`)
}

// 匿名填报用的接口，都在 /public 下面，不用登录
// submit 那个 clientToken 是由调用方塞进 headers 的，用来防重复提交
export const publicApi = {
  form: (daiMa: string) => request.get(`/public/forms/${daiMa}`) as Promise<Record<string, any>>,
  share: (lingPai: string, miMa?: string) =>
    request.get(`/public/shares/${lingPai}`, { params: miMa ? { password: miMa } : {} }) as Promise<Record<string, any>>,
  access: (daiMa: string, miMa: string) => request.post(`/public/forms/${daiMa}/access`, { password: miMa }),
  submit: (daiMa: string, shuJu: unknown, touBu: Record<string, string> = {}) =>
    request.post(`/public/forms/${daiMa}/submissions`, shuJu, { headers: touBu }) as Promise<{ submissionNo: string }>,
  result: (daiMa: string, tiJiaoHao: string) => request.get(`/public/forms/${daiMa}/result/${tiJiaoHao}`),
  unique: (daiMa: string, shuJu: unknown) => request.post(`/public/forms/${daiMa}/validate-unique`, shuJu)
}

// 数据查询、统计、导出、AI 复核结果都在这儿
// export 那个要拿 blob，浏览器那边自己转文件下载
export const dataApi = {
  query: (id: number, shuJu: unknown) =>
    request.post(`/forms/${id}/submissions/query`, shuJu) as Promise<PageResult<Record<string, any>>>,
  detail: (id: number, sid: number) => request.get(`/forms/${id}/submissions/${sid}`),
  remove: (id: number, sid: number) => request.delete(`/forms/${id}/submissions/${sid}`),
  overview: (id: number) => request.get(`/forms/${id}/stats/overview`) as Promise<Record<string, number>>,
  trend: (id: number, canShu: Record<string, unknown>) => request.get(`/forms/${id}/stats/trend`, { params: canShu }),
  channels: (id: number) => request.get(`/forms/${id}/stats/channels`) as Promise<Record<string, any>[]>,
  export: (id: number, shuJu: unknown) =>
    request.post(`/forms/${id}/exports`, shuJu, { responseType: 'blob' }) as unknown as Promise<Blob>,
  aiResults: (id: number, canShu: Record<string, unknown>) => request.get(`/forms/${id}/ai/results`, { params: canShu }),
  review: (id: number, checkId: number, jieGuo: string, beiZhu: string) =>
    request.post(`/forms/${id}/ai/results/${checkId}/review`, { result: jieGuo, remark: beiZhu }),
  aiHealth: () => request.get('/ai/health') as Promise<Record<string, any>>
}

// 系统管理那几个页面用的，用户、角色、部门、审计日志
export const systemApi = {
  users: () => request.get('/system/users'),
  roles: () => request.get('/system/roles'),
  depts: () => request.get('/system/depts'),
  audit: (canShu: Record<string, unknown>) => request.get('/system/audit/logs', { params: canShu })
}
