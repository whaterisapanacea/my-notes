import type { FieldSchema, FormSchema } from '@/validation/engine'
import { createField, nextKey } from './fieldDefs'

export interface SceneTemplate {
  id: string
  name: string
  description: string
  icon: string
  build: () => FormSchema
}

interface FieldOptions {
  required?: boolean
  width?: number
  placeholder?: string
  options?: { label: string; value: string }[]
  rules?: Record<string, any>[]
  props?: Record<string, any>
}

function buildField(type: string, key: string, label: string, opts: FieldOptions = {}): FieldSchema {
  // 先拿一个字段模板出来，再把外面传进来的配置盖上去
  const ziDuan = createField(type)

  ziDuan.key = key
  ziDuan.label = label
  ziDuan.required = !!opts.required

  if (opts.width) {
    ziDuan.width = opts.width
  }
  if (opts.placeholder) {
    ziDuan.placeholder = opts.placeholder
  }

  // options 和 props 都是往 props 里塞，分两步写清楚点
  if (opts.options) {
    const yuanYouShuXing = ziDuan.props ?? {}
    ziDuan.props = { ...yuanYouShuXing, options: opts.options }
  }
  if (opts.props) {
    const yuanYouShuXing = ziDuan.props ?? {}
    ziDuan.props = { ...yuanYouShuXing, ...opts.props }
  }

  // 规则没传就给个空数组，省得后面用的时候还得判空
  ziDuan.validators = opts.rules ?? []
  return ziDuan
}

const requiredRule = (message: string) => ({
  id: nextKey('rule'),
  type: 'required',
  message: message,
  severity: 'error',
  trigger: ['blur', 'submit']
})

const rule = (type: string, message: string, params: Record<string, any> = {}) => {
  // 公共部分先拼好，再把各规则自己的参数摊进来
  const jiChuGuiZe = {
    id: nextKey('rule'),
    type: type,
    message: message,
    severity: 'error',
    trigger: ['submit']
  }
  const heBingHouDeGuiZe = { ...jiChuGuiZe, ...params }
  return heBingHouDeGuiZe
}

function baseSchema(title: string, formCode: string, description: string, fields: FieldSchema[]): FormSchema {
  // 模板共用的外壳，布局和设置基本都长一样
  const buJuSheZhi = { labelWidth: 110, labelPosition: 'right', columns: 2 }
  const biaoDanSheZhi = {
    submitText: '提交',
    allowDraft: true,
    showProgress: true,
    messageAfterSubmit: '提交成功，感谢配合'
  }

  return {
    schemaVersion: '1.0',
    formCode: formCode,
    title: title,
    description: description,
    layout: buJuSheZhi,
    settings: biaoDanSheZhi,
    fields: fields
  }
}

// 下面这几个是内置场景模板，数据是产品那边定好的，别随手改
// 要加新模板就往后追加，改老模板容易把已经用上的表单搞乱
export const SCENE_TEMPLATES: SceneTemplate[] = [
  // 信息安全自查，这个是最常用的一个
  {
    id: 'security', name: '信息安全自查表', description: '风险等级、整改情况、佐证材料', icon: 'Lock',
    build: () => baseSchema('信息安全自查表', 'SEC_CHECK_' + Date.now().toString().slice(-6), '请如实填写信息安全自查情况。', [
      buildField('input', 'reporterName', '填报人', { required: true, rules: [requiredRule('请填写填报人'), rule('length', '姓名长度 2~30 个字符', { min: 2, max: 30 })] }),
      buildField('input', 'phone', '联系电话', { required: true, rules: [requiredRule('请填写联系电话'), rule('phone', '请输入正确的手机号'), rule('unique', '该手机号已提交过', { scope: 'form' })] }),
      buildField('deptPicker', 'department', '所属部门', { required: true, rules: [requiredRule('请选择所属部门')] }),
      buildField('date', 'checkDate', '自查日期', { required: true, rules: [requiredRule('请选择自查日期')] }),
      buildField('radio', 'riskLevel', '风险等级', { required: true, options: [{ label: '低', value: 'LOW' }, { label: '中', value: 'MEDIUM' }, { label: '高', value: 'HIGH' }], rules: [requiredRule('请选择风险等级')] }),
      buildField('textarea', 'riskDesc', '风险描述', { width: 24, props: { rows: 4, maxLength: 500 }, rules: [rule('length', '描述不超过 500 字', { max: 500 })] }),
      buildField('upload', 'evidence', '佐证材料', { width: 24, rules: [rule('fileCount', '最多上传 3 个文件', { max: 3 })] })
    ])
  },
  // 满意度调查，字段少，适合发出去做小调研
  {
    id: 'satisfaction', name: '满意度调查', description: '快速收集评分与意见', icon: 'Star',
    build: () => baseSchema('满意度调查', 'SATISFACTION_' + Date.now().toString().slice(-6), '感谢参与，请留下真实反馈。', [
      buildField('rate', 'score', '总体满意度', { required: true, rules: [requiredRule('请选择总体满意度')] }),
      buildField('radio', 'channel', '了解渠道', { options: [{ label: '公司通知', value: 'NOTICE' }, { label: '同事介绍', value: 'COLLEAGUE' }, { label: '其他', value: 'OTHER' }] }),
      buildField('textarea', 'comment', '意见与建议', { width: 24, props: { rows: 4, maxLength: 500 }, rules: [rule('length', '不超过 500 字', { max: 500 })] })
    ])
  },
  // 供应商信息采集，带资质附件上传
  {
    id: 'supplier', name: '供应商信息采集', description: '企业信息、联系人、资质附件', icon: 'OfficeBuilding',
    build: () => baseSchema('供应商信息采集表', 'SUPPLIER_' + Date.now().toString().slice(-6), '请填写企业信息并上传资质材料。', [
      buildField('input', 'company', '企业名称', { required: true, rules: [requiredRule('请填写企业名称')] }),
      buildField('input', 'contact', '联系人', { required: true, rules: [requiredRule('请填写联系人')] }),
      buildField('input', 'phone', '联系电话', { required: true, rules: [requiredRule('请填写联系电话'), rule('phone', '请输入正确的手机号')] }),
      buildField('input', 'email', '联系邮箱', { rules: [rule('email', '请输入正确的邮箱')] }),
      buildField('address', 'address', '企业地址', { width: 24 }),
      buildField('upload', 'license', '营业执照', { width: 24, rules: [rule('fileCount', '请上传 1~3 个文件', { min: 1, max: 3 })] })
    ])
  },
  // 隐患排查登记，安全检查那边经常用
  {
    id: 'hazard', name: '隐患排查登记', description: '隐患位置、等级、整改期限', icon: 'Warning',
    build: () => baseSchema('隐患排查登记表', 'HAZARD_' + Date.now().toString().slice(-6), '发现隐患请及时登记并跟踪整改。', [
      buildField('input', 'title', '隐患名称', { required: true, rules: [requiredRule('请填写隐患名称')] }),
      buildField('address', 'location', '隐患位置', { width: 24, required: true, rules: [requiredRule('请填写隐患位置')] }),
      buildField('radio', 'level', '隐患等级', { required: true, options: [{ label: '一般', value: 'LOW' }, { label: '较大', value: 'MEDIUM' }, { label: '重大', value: 'HIGH' }], rules: [requiredRule('请选择隐患等级')] }),
      buildField('date', 'deadline', '整改期限', { required: true, rules: [requiredRule('请选择整改期限')] }),
      buildField('textarea', 'measure', '整改措施', { width: 24, props: { rows: 4 } })
    ])
  },
  // 培训报名，就四个字段，凑数用的
  {
    id: 'signup', name: '培训报名', description: '姓名、部门、参加人数', icon: 'User',
    build: () => baseSchema('培训报名表', 'SIGNUP_' + Date.now().toString().slice(-6), '请填写报名信息。', [
      buildField('input', 'name', '姓名', { required: true, rules: [requiredRule('请填写姓名')] }),
      buildField('deptPicker', 'dept', '所属部门', { required: true, rules: [requiredRule('请选择部门')] }),
      buildField('input', 'phone', '联系电话', { required: true, rules: [requiredRule('请填写联系电话'), rule('phone', '请输入正确的手机号')] }),
      buildField('number', 'count', '参加人数', { required: true, props: { min: 1, max: 100, precision: 0 }, rules: [requiredRule('请填写参加人数'), rule('numberRange', '人数在 1~100 之间', { min: 1, max: 100 })] })
    ])
  }
]

/** 无大模型 Key 时的本地智能生成：按关键词匹配字段与校验规则，可降级、可再编辑。 */
export function generateFromPrompt(prompt: string): { title: string; description: string; fields: FieldSchema[] } {
  const wenBen = prompt.trim()

  // 标题先清洗一下，洗不出来就给个兜底的
  const qingXiHouDeBiaoTi = cleanTitle(wenBen)
  let biaoTi = qingXiHouDeBiaoTi
  if (!biaoTi) {
    biaoTi = '自定义采集表'
  }

  const ziDuanLieBiao: FieldSchema[] = []

  // 小工具函数，省得每行都写 fields.push(buildField(...))，太长了
  const tianJiaZiDuan = (type: string, key: string, label: string, opts?: FieldOptions) => {
    const xinZiDuan = buildField(type, key, label, opts)
    ziDuanLieBiao.push(xinZiDuan)
  }

  // 先按几个典型场景整组匹配，匹配上就直接给一套字段
  if (/自查|安全检查|安全检查表/.test(wenBen)) {
    tianJiaZiDuan('input', 'reporterName', '填报人', { required: true, rules: [requiredRule('请填写填报人')] })
    tianJiaZiDuan('deptPicker', 'department', '所属部门', { required: true, rules: [requiredRule('请选择部门')] })
    tianJiaZiDuan('date', 'checkDate', '检查日期', { required: true, rules: [requiredRule('请选择日期')] })
    tianJiaZiDuan('radio', 'riskLevel', '风险等级', { required: true, options: [{ label: '低', value: 'LOW' }, { label: '中', value: 'MEDIUM' }, { label: '高', value: 'HIGH' }], rules: [requiredRule('请选择风险等级')] })
    tianJiaZiDuan('textarea', 'riskDesc', '情况说明', { width: 24 })
    tianJiaZiDuan('upload', 'evidence', '佐证材料', { width: 24 })
  } else if (/满意度|评价|反馈|培训/.test(wenBen)) {
    tianJiaZiDuan('rate', 'score', '总体评分', { required: true, rules: [requiredRule('请选择评分')] })
    tianJiaZiDuan('textarea', 'comment', '意见与建议', { width: 24 })
  } else if (/供应商|供应商信息|资质/.test(wenBen)) {
    tianJiaZiDuan('input', 'company', '企业名称', { required: true, rules: [requiredRule('请填写企业名称')] })
    tianJiaZiDuan('input', 'contact', '联系人', { required: true, rules: [requiredRule('请填写联系人')] })
    tianJiaZiDuan('input', 'phone', '联系电话', { required: true, rules: [requiredRule('请填写联系电话'), rule('phone', '请输入正确的手机号')] })
    tianJiaZiDuan('upload', 'license', '资质附件', { width: 24 })
  }

  // 再按关键词一个个补字段
  // 这里我偷了个懒，用元组把“正则、类型、key、标题、参数”打包，加一行就能多认一个词
  const guanJianCiZiDuan: [RegExp, string, string, string, FieldOptions?][] = [
    [/联系人|填报人|姓名|负责人/, 'input', 'name', '姓名', { required: true, rules: [requiredRule('请填写姓名')] }],
    [/手机|电话|联系方式/, 'input', 'phone', '联系电话', { required: true, rules: [requiredRule('请填写联系电话'), rule('phone', '请输入正确的手机号'), rule('unique', '该号码已提交过', { scope: 'form' })] }],
    [/邮箱/, 'input', 'email', '邮箱', { rules: [rule('email', '请输入正确的邮箱')] }],
    [/身份证/, 'input', 'idNo', '身份证号', { rules: [rule('idCard', '请输入正确的身份证号')] }],
    [/金额|预算|费用/, 'number', 'amount', '金额', { rules: [rule('numberRange', '金额不能为负', { min: 0, precision: 2 })] }],
    [/日期|时间|截止/, 'date', 'date', '日期', { required: true, rules: [requiredRule('请选择日期')] }],
    [/部门/, 'deptPicker', 'department', '所属部门', { required: true, rules: [requiredRule('请选择部门')] }],
    [/地址|位置/, 'address', 'address', '地址', { width: 24 }],
    [/附件|材料|证明|文件/, 'upload', 'files', '附件', { width: 24, rules: [rule('fileCount', '最多 3 个文件', { max: 3 })] }],
    [/意见|建议|描述|说明|备注/, 'textarea', 'description', '说明', { width: 24, props: { rows: 4, maxLength: 500 } }],
    [/评分|满意度|星级/, 'rate', 'score', '评分', { required: true, rules: [requiredRule('请选择评分')] }],
    [/风险|等级|级别/, 'radio', 'level', '等级', { required: true, options: [{ label: '低', value: 'LOW' }, { label: '中', value: 'MEDIUM' }, { label: '高', value: 'HIGH' }], rules: [requiredRule('请选择等级')] }]
  ]

  for (const [zhengZe, leiXing, ziDuanKey, biaoQian, canShu] of guanJianCiZiDuan) {
    if (!zhengZe.test(wenBen)) {
      continue
    }
    // 已经加过同 key 的字段就别重复加了
    let yiJingYou = false
    for (const yiYouZiDuan of ziDuanLieBiao) {
      if (yiYouZiDuan.key === ziDuanKey) {
        yiJingYou = true
        break
      }
    }
    if (!yiJingYou) {
      tianJiaZiDuan(leiXing, ziDuanKey, biaoQian, canShu)
    }
  }

  // 一个都没匹配上，就给个最基础的姓名 + 电话 + 备注，总比空表单强
  if (!ziDuanLieBiao.length) {
    tianJiaZiDuan('input', 'name', '填报人', { required: true, rules: [requiredRule('请填写填报人')] })
    tianJiaZiDuan('input', 'phone', '联系电话', { required: true, rules: [requiredRule('请填写联系电话'), rule('phone', '请输入正确的手机号')] })
    tianJiaZiDuan('textarea', 'remark', '备注', { width: 24 })
  }

  // 描述就截前 120 个字，太长了界面上也放不下
  return { title: biaoTi, description: wenBen.slice(0, 120), fields: ziDuanLieBiao }
}

function cleanTitle(text: string): string {
  // 把“帮我做一个”“生成”这种口头语去掉，剩下的当标题
  let qingXiHou = text.replace(/^(请)?(帮我|帮我做一个|做一个|设计一个|生成|我需要|创建一个)/, '')
  // 结尾的“的”“表”“单”也去掉，标题看着干净点
  qingXiHou = qingXiHou.replace(/[的表单表]$/, '')
  // 太长了截断，40 个字够用了
  qingXiHou = qingXiHou.slice(0, 40)
  qingXiHou = qingXiHou.trim()
  return qingXiHou
}
