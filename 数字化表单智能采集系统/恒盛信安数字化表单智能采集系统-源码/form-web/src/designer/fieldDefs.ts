import type { FieldSchema } from '@/validation/engine'

export interface FieldDef {
  type: string
  name: string
  icon: string
  group: string
  container?: boolean
  data?: boolean
  defaults: () => Record<string, any>
}

// 生成 key 用的自增序号，放模块级，页面不刷新就一直往上加
let seq = 0

export function nextKey(prefix = 'field'): string {
  seq += 1

  // 时间戳转 36 进制短一点，再加个自增号，基本不会重复
  const shiJianChuo = Date.now().toString(36)
  const xuLieHao = seq.toString(36)

  return `${prefix}_${shiJianChuo}_${xuLieHao}`
}

// 左侧组件面板就是照着这个数组渲染的
// 加新组件记得把 type 跟 FieldRenderer 那边对上，不然拖出来是空白
export const FIELD_DEFS: FieldDef[] = [
  // 基础字段
  { type: 'input', name: '单行文本', icon: 'Edit', group: '基础字段', defaults: () => ({ label: '单行文本', placeholder: '请输入', required: false, width: 12, validators: [] }) },
  { type: 'textarea', name: '多行文本', icon: 'Tickets', group: '基础字段', defaults: () => ({ label: '多行文本', placeholder: '请输入', width: 24, props: { rows: 4, maxLength: 500 }, validators: [] }) },
  { type: 'number', name: '数字输入', icon: 'Odometer', group: '基础字段', defaults: () => ({ label: '数字', width: 12, props: { min: 0, max: 1000000, precision: 2 }, validators: [] }) },
  // 选择字段
  { type: 'radio', name: '单选框', icon: 'CircleCheck', group: '选择字段', defaults: () => ({ label: '单选', width: 12, props: { options: [{ label: '选项一', value: 'A' }, { label: '选项二', value: 'B' }] }, validators: [] }) },
  { type: 'checkbox', name: '多选框', icon: 'CheckBox', group: '选择字段', defaults: () => ({ label: '多选', width: 12, props: { options: [{ label: '选项一', value: 'A' }, { label: '选项二', value: 'B' }] }, validators: [] }) },
  { type: 'select', name: '下拉选择', icon: 'ArrowDown', group: '选择字段', defaults: () => ({ label: '下拉选择', width: 12, props: { options: [{ label: '选项一', value: 'A' }, { label: '选项二', value: 'B' }] }, validators: [] }) },
  { type: 'date', name: '日期', icon: 'Calendar', group: '选择字段', defaults: () => ({ label: '日期', width: 12, props: { format: 'YYYY-MM-DD' }, validators: [] }) },
  { type: 'time', name: '时间', icon: 'Clock', group: '选择字段', defaults: () => ({ label: '时间', width: 12, validators: [] }) },
  { type: 'dateRange', name: '日期区间', icon: 'Calendar', group: '选择字段', defaults: () => ({ label: '日期区间', width: 24, validators: [] }) },
  { type: 'switch', name: '开关', icon: 'Switch', group: '选择字段', defaults: () => ({ label: '开关', width: 12, validators: [] }) },
  // 高级字段
  { type: 'rate', name: '评分', icon: 'Star', group: '高级字段', defaults: () => ({ label: '评分', width: 12, props: { max: 5 }, validators: [] }) },
  { type: 'slider', name: '滑块', icon: 'Sort', group: '高级字段', defaults: () => ({ label: '滑块', width: 24, props: { min: 0, max: 100, step: 1 }, validators: [] }) },
  { type: 'upload', name: '附件上传', icon: 'Upload', group: '高级字段', defaults: () => ({ label: '附件', width: 24, props: { accept: '.pdf,.doc,.docx,.png,.jpg', maxSizeMb: 10, maxCount: 3 }, validators: [] }) },
  { type: 'image', name: '图片上传', icon: 'Picture', group: '高级字段', defaults: () => ({ label: '图片', width: 24, props: { accept: '.png,.jpg,.jpeg', maxSizeMb: 10, maxCount: 3 }, validators: [] }) },
  { type: 'address', name: '地址', icon: 'Location', group: '高级字段', defaults: () => ({ label: '地址', width: 24, validators: [] }) },
  { type: 'userPicker', name: '人员选择', icon: 'User', group: '高级字段', defaults: () => ({ label: '人员', width: 12, validators: [] }) },
  { type: 'deptPicker', name: '部门选择', icon: 'OfficeBuilding', group: '高级字段', defaults: () => ({ label: '部门', width: 12, validators: [] }) },
  { type: 'cascader', name: '级联选择', icon: 'Share', group: '高级字段', defaults: () => ({ label: '级联选择', width: 24, props: { options: [] }, validators: [] }) },
  { type: 'formula', name: '计算字段', icon: 'Calculator', group: '高级字段', defaults: () => ({ label: '计算结果', width: 12, formula: '', validators: [] }) },
  // 布局容器，这些自己没值，就是用来装子字段的
  { type: 'group', name: '分组', icon: 'Folder', group: '布局容器', container: true, defaults: () => ({ label: '分组', width: 24, children: [], validators: [] }) },
  { type: 'columns', name: '多列布局', icon: 'Grid', group: '布局容器', container: true, defaults: () => ({ label: '两列布局', width: 24, children: [], validators: [] }) },
  { type: 'subform', name: '子表单', icon: 'List', group: '布局容器', container: true, defaults: () => ({ label: '明细表', width: 24, children: [], validators: [] }) },
  { type: 'divider', name: '分割线', icon: 'Minus', group: '布局容器', defaults: () => ({ label: '分割线', width: 24, validators: [] }) },
  { type: 'paragraph', name: '说明文字', icon: 'Document', group: '布局容器', defaults: () => ({ label: '说明文字', width: 24, props: { content: '请填写以下信息' }, validators: [] }) },
  { type: 'spacer', name: '空白间隔', icon: 'Rank', group: '布局容器', defaults: () => ({ label: '间隔', width: 24, validators: [] }) }
]

// 面板上的分组顺序，跟上面 group 的值必须对得上
export const FIELD_GROUPS = ['基础字段', '选择字段', '高级字段', '布局容器']

export function fieldDef(type: string): FieldDef {
  // 按 type 找定义，找不到就用第一个兜底
  // 别在这里抛错，不然一个脏数据就能把整个设计器搞白屏
  let zhaoDaoDeDingYi = FIELD_DEFS.find((dingYi) => dingYi.type === type)
  if (!zhaoDaoDeDingYi) {
    zhaoDaoDeDingYi = FIELD_DEFS[0]
  }
  return zhaoDaoDeDingYi
}

export function createField(type: string): FieldSchema {
  const dingYi = fieldDef(type)

  // id 和 key 都生成新的，注意这是两次调用，值不一样
  const xinZiDuan: FieldSchema = {
    id: nextKey(type),
    key: nextKey(type),
    type: type,
    ...dingYi.defaults()
  }

  // 容器类字段得保证有 children，不然拖东西进去没地方放
  if (dingYi.container && !xinZiDuan.children) {
    xinZiDuan.children = []
  }

  return xinZiDuan
}

// 规则类型下拉框用的，value 必须跟后端 DSL 里的 type 一模一样
// 改这里之前先去 engine.ts 看看有没有对应的分支，别加了选项结果不生效
export const RULE_TYPES = [
  { value: 'required', label: '必填', simple: true },
  { value: 'length', label: '字符长度', simple: true },
  { value: 'numberRange', label: '数值范围', simple: true },
  { value: 'pattern', label: '正则表达式', simple: false },
  { value: 'email', label: '邮箱格式', simple: true },
  { value: 'phone', label: '手机号格式', simple: true },
  { value: 'idCard', label: '身份证号', simple: true },
  { value: 'url', label: '网址格式', simple: true },
  { value: 'postalCode', label: '邮政编码', simple: true },
  { value: 'dateRange', label: '日期范围', simple: false },
  { value: 'timeRange', label: '时间范围', simple: false },
  { value: 'fileType', label: '文件类型', simple: false },
  { value: 'fileSize', label: '文件大小', simple: false },
  { value: 'fileCount', label: '文件数量', simple: false },
  { value: 'unique', label: '内容唯一', simple: true },
  { value: 'compare', label: '跨字段比较', simple: false },
  { value: 'expression', label: '计算表达式', simple: false },
  { value: 'asyncRemote', label: '远程校验', simple: false },
  { value: 'custom', label: '自定义校验器', simple: false }
] as const

// 显示条件里的操作符，同样得跟 engine.ts 的 compare 对上
export const CONDITION_OPERATORS = [
  { value: 'eq', label: '等于' },
  { value: 'ne', label: '不等于' },
  { value: 'in', label: '属于列表' },
  { value: 'notIn', label: '不属于列表' },
  { value: 'gt', label: '大于' },
  { value: 'ge', label: '大于等于' },
  { value: 'lt', label: '小于' },
  { value: 'le', label: '小于等于' },
  { value: 'contains', label: '包含' },
  { value: 'empty', label: '为空' },
  { value: 'notEmpty', label: '不为空' }
]
