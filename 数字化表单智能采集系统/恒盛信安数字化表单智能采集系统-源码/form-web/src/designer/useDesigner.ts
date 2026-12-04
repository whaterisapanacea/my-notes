import { computed, ref } from 'vue'
import { ElMessage } from 'element-plus'
import type { FieldSchema, FormSchema, ValidationRule } from '@/validation/engine'
import { createField, nextKey } from './fieldDefs'
import { formApi } from '@/api'

function emptySchema(): FormSchema {
  // 新建表单用的空壳子
  // 布局和设置先给几个默认值，不然面板上全是空的，用户看着一脸懵
  return {
    schemaVersion: '1.0',
    title: '未命名表单',
    description: '',
    layout: { labelWidth: 110, labelPosition: 'right', columns: 2 },
    settings: { submitText: '提交', allowDraft: true, showProgress: true },
    fields: []
  }
}

export function useDesigner(formId: number) {
  // schema 是设计器里唯一的数据源，改啥都往它身上改
  const schema = ref<FormSchema>(emptySchema())
  // 表单详情，标题啊状态啊这些，跟 schema 分开放
  const detail = ref<Record<string, any>>({})
  // 乐观锁用的版本号，保存的时候得带回去，不然会覆盖别人的修改
  const revision = ref(0)
  // 发布版本号，跟 revision 不是一回事，别搞混了
  const versionNo = ref(1)
  // 当前选中的字段路径，空串表示啥也没选
  const selected = ref('')
  const saving = ref(false)
  // 设计器自检出来的问题，只用来提示，不拦着保存
  const issues = ref<{ path: string; message: string }[]>([])

  // 顶层字段列表，模板里直接用它渲染
  const fields = computed(() => schema.value.fields ?? [])

  function parsePath(path: string): number[] {
    // 空路径就是根，返回空数组
    if (!path) {
      return []
    }
    // 路径长这样：'0.2.1'，按点拆开再转成数字
    const duanLieBiao = path.split('.')
    const suoYinLieBiao: number[] = []
    for (const yiDuan of duanLieBiao) {
      suoYinLieBiao.push(Number(yiDuan))
    }
    return suoYinLieBiao
  }

  function getArray(parentPath: string): FieldSchema[] {
    // 根路径的话，顺手保证 schema.fields 一定是个数组
    // 这里用了 ??= 的写法，第一次进来会顺手初始化一下
    if (!parentPath) {
      if (!schema.value.fields) {
        schema.value.fields = []
      }
      return schema.value.fields
    }

    // 一层一层往下钻，钻到最后拿到的就是父容器里的字段数组
    let dangQianLieBiao = schema.value.fields ?? []
    const suoYinLieBiao = parsePath(parentPath)
    for (const suoYin of suoYinLieBiao) {
      const ziDuan = dangQianLieBiao[suoYin]
      if (ziDuan && ziDuan.children) {
        dangQianLieBiao = ziDuan.children
      } else {
        // 路径不对或者中间断了，返回空数组，别让外面拿到 undefined 崩掉
        dangQianLieBiao = []
      }
    }
    return dangQianLieBiao
  }

  function getField(path: string): FieldSchema | undefined {
    const suoYinLieBiao = parsePath(path)
    let dangQianLieBiao = schema.value.fields ?? []
    let zhaoDaoDeZiDuan: FieldSchema | undefined

    for (const suoYin of suoYinLieBiao) {
      zhaoDaoDeZiDuan = dangQianLieBiao[suoYin]
      if (!zhaoDaoDeZiDuan) {
        return undefined
      }
      dangQianLieBiao = zhaoDaoDeZiDuan.children ?? []
    }

    // 空路径的时候这里就是 undefined，符合预期
    return zhaoDaoDeZiDuan
  }

  function fieldLabel(path: string): string {
    // 拿不到字段就退回路径本身，至少界面上不会显示个空白
    const ziDuan = getField(path)
    if (!ziDuan) {
      return path
    }
    if (ziDuan.label) {
      return ziDuan.label
    }
    if (ziDuan.key) {
      return ziDuan.key
    }
    return path
  }

  function addField(type: string, parentPath = '', index?: number): string {
    const xinZiDuan = createField(type)
    const muBiaoLieBiao = getArray(parentPath)

    // 不传 index 就加到最后，传了就夹在合法范围里，防止越界
    let chaRuWeiZhi = muBiaoLieBiao.length
    if (index !== undefined) {
      chaRuWeiZhi = Math.max(0, Math.min(index, muBiaoLieBiao.length))
    }
    muBiaoLieBiao.splice(chaRuWeiZhi, 0, xinZiDuan)

    // 加完顺手选中新字段，用户就不用自己再点一下了
    if (parentPath) {
      selected.value = `${parentPath}.${chaRuWeiZhi}`
    } else {
      selected.value = String(chaRuWeiZhi)
    }
    return selected.value
  }

  function removeField(path: string) {
    const suoYinLieBiao = parsePath(path)
    if (!suoYinLieBiao.length) {
      return
    }

    // 父路径 = 去掉最后一段
    const fuLuJingDuan = suoYinLieBiao.slice(0, -1)
    const fuLuJing = fuLuJingDuan.join('.')
    const muBiaoLieBiao = getArray(fuLuJing)

    const zuiHouYiGeSuoYin = suoYinLieBiao[suoYinLieBiao.length - 1]
    muBiaoLieBiao.splice(zuiHouYiGeSuoYin, 1)

    // 删完如果选中的正好是它或者它的子级，得把选中状态清掉
    clearPathSelection(path)
  }

  function duplicateField(path: string) {
    const yuanZiDuan = getField(path)
    if (!yuanZiDuan) {
      return
    }

    // 深拷贝一下再改，不然改副本会把原字段也带跑偏
    // 这个坑我踩过，复制完两个字段一起变，查了好久
    const xuLieHuaWenBen = JSON.stringify(yuanZiDuan)
    const fuBenZiDuan = JSON.parse(xuLieHuaWenBen) as FieldSchema

    const leiXing = yuanZiDuan.type || 'field'
    fuBenZiDuan.id = nextKey(leiXing)
    fuBenZiDuan.key = nextKey(leiXing)

    // 子字段的 id/key 也得重新生成，不然会有重复 key
    renumber(fuBenZiDuan)

    const suoYinLieBiao = parsePath(path)
    const fuLuJingDuan = suoYinLieBiao.slice(0, -1)
    const muBiaoLieBiao = getArray(fuLuJingDuan.join('.'))

    const yuanSuoYin = suoYinLieBiao[suoYinLieBiao.length - 1]
    // 插在原字段后面，这样看起来才像“复制了一份”
    muBiaoLieBiao.splice(yuanSuoYin + 1, 0, fuBenZiDuan)

    // 选中刚复制出来的那个
    const xinSuoYinLieBiao = fuLuJingDuan.concat(yuanSuoYin + 1)
    selected.value = xinSuoYinLieBiao.join('.')
  }

  function renumber(field: FieldSchema) {
    // 递归把子字段的 id 和 key 都换新的
    const ziDuanLieBiao = field.children ?? []
    for (const ziDuan of ziDuanLieBiao) {
      const leiXing = ziDuan.type || 'field'
      ziDuan.id = nextKey(leiXing)
      ziDuan.key = nextKey(leiXing)
      renumber(ziDuan)
    }
  }

  function moveField(path: string, delta: number) {
    const suoYinLieBiao = parsePath(path)
    if (!suoYinLieBiao.length) {
      return
    }

    const fuLuJingDuan = suoYinLieBiao.slice(0, -1)
    const fuLuJing = fuLuJingDuan.join('.')
    const muBiaoLieBiao = getArray(fuLuJing)

    const yuanWeiZhi = suoYinLieBiao[suoYinLieBiao.length - 1]
    const xinWeiZhi = yuanWeiZhi + delta

    // 越界了就不动，别把字段挪到数组外面去
    if (xinWeiZhi < 0 || xinWeiZhi >= muBiaoLieBiao.length) {
      return
    }

    // 交换两个位置，用个临时变量，简单明了
    const linShiCunChu = muBiaoLieBiao[yuanWeiZhi]
    muBiaoLieBiao[yuanWeiZhi] = muBiaoLieBiao[xinWeiZhi]
    muBiaoLieBiao[xinWeiZhi] = linShiCunChu

    if (fuLuJing) {
      selected.value = `${fuLuJing}.${xinWeiZhi}`
    } else {
      selected.value = String(xinWeiZhi)
    }
  }

  /** 拖拽排序/跨容器移动。path 均为父级路径。 */
  function applyDrag(fromParent: string, toParent: string, oldIndex: number, newIndex: number): boolean {
    // palette 是左边的组件面板，从面板拖过来不叫“移动”，后面会直接拒掉
    // 这里先把数组取出来是因为 getArray 有初始化的副作用，顺序别调
    let laiYuanLuJing = fromParent
    if (fromParent === 'palette') {
      laiYuanLuJing = ''
    }
    const laiYuanLieBiao = getArray(laiYuanLuJing)
    const muBiaoLieBiao = getArray(toParent)

    if (fromParent === 'palette') {
      return false
    }

    // 同一个容器里挪位置，最简单：先删掉再插进去
    if (fromParent === toParent) {
      if (oldIndex === newIndex) {
        return true
      }
      const beiShanChuDe = laiYuanLieBiao.splice(oldIndex, 1)
      const yiDongYuanSu = beiShanChuDe[0]
      laiYuanLieBiao.splice(newIndex, 0, yiDongYuanSu)
      if (toParent) {
        selected.value = `${toParent}.${newIndex}`
      } else {
        selected.value = String(newIndex)
      }
      return true
    }

    // 跨容器：先算出被拖字段自己的路径
    // 防止有人把一个大容器拖进它自己的子级里，那样数据就成环了
    let yiDongZiDuanLuJing = String(oldIndex)
    if (fromParent) {
      yiDongZiDuanLuJing = `${fromParent}.${oldIndex}`
    }
    const ziJiLuJingQianZhui = yiDongZiDuanLuJing + '.'
    if (toParent.startsWith(ziJiLuJingQianZhui)) {
      ElMessage.warning('不能把容器拖进它自己的子级')
      return false
    }

    const beiShanChuDe = laiYuanLieBiao.splice(oldIndex, 1)
    const yiDongYuanSu = beiShanChuDe[0]
    if (!yiDongYuanSu) {
      return false
    }

    // 目标位置也可能越界，夹一下再插
    const chaRuWeiZhi = Math.min(newIndex, muBiaoLieBiao.length)
    muBiaoLieBiao.splice(chaRuWeiZhi, 0, yiDongYuanSu)

    if (toParent) {
      selected.value = `${toParent}.${newIndex}`
    } else {
      selected.value = String(newIndex)
    }
    return true
  }

  function updateField(path: string, patch: Partial<FieldSchema>) {
    const ziDuan = getField(path)
    if (ziDuan) {
      Object.assign(ziDuan, patch)
    }
  }

  function updateProps(path: string, patch: Record<string, any>) {
    const ziDuan = getField(path)
    if (!ziDuan) {
      return
    }
    // 属性是合并不是覆盖，原来配的东西得留着
    const yuanYouShuXing = ziDuan.props ?? {}
    const heBingHouShuXing: Record<string, any> = { ...yuanYouShuXing, ...patch }
    ziDuan.props = heBingHouShuXing
  }

  function addRule(path: string, type: string) {
    const ziDuan = getField(path)
    if (!ziDuan) {
      return
    }

    // 默认提示语里要带字段名，没有 label 就用 key，再没有就给个兜底的
    let yongYuTiShiDeBiaoQian = '该字段'
    if (ziDuan.label) {
      yongYuTiShiDeBiaoQian = ziDuan.label
    } else if (ziDuan.key) {
      yongYuTiShiDeBiaoQian = ziDuan.key
    }

    const xinGuiZe: ValidationRule = {
      id: nextKey('rule'),
      type: type,
      message: defaultMessage(type, yongYuTiShiDeBiaoQian),
      severity: 'error',
      trigger: ['blur', 'submit']
    }

    if (!ziDuan.validators) {
      ziDuan.validators = []
    }
    ziDuan.validators.push(xinGuiZe)
  }

  function updateRule(path: string, index: number, patch: Partial<ValidationRule>) {
    const ziDuan = getField(path)
    if (!ziDuan) {
      return
    }
    if (!ziDuan.validators) {
      return
    }
    const guiZe = ziDuan.validators[index]
    if (guiZe) {
      Object.assign(guiZe, patch)
    }
  }

  function removeRule(path: string, index: number) {
    const ziDuan = getField(path)
    if (!ziDuan) {
      return
    }
    if (!ziDuan.validators) {
      return
    }
    ziDuan.validators.splice(index, 1)
  }

  function clearPathSelection(path: string) {
    const dangQianXuanZhong = selected.value

    // 选中的就是被删的那个
    if (dangQianXuanZhong === path) {
      selected.value = ''
      return
    }

    // 选中的是被删字段的子级，也得清掉
    if (dangQianXuanZhong.startsWith(path + '.')) {
      selected.value = ''
    }
  }

  function applyGenerated(generated: { title: string; description: string; fields: FieldSchema[] }) {
    // AI 或者模板生成的结果直接盖过来，原来的 schema 就不要了
    schema.value.title = generated.title
    schema.value.description = generated.description
    schema.value.fields = generated.fields
    selected.value = ''

    const shengChengGeShu = generated.fields.length
    ElMessage.success(`已生成 ${shengChengGeShu} 个字段，可继续拖拽调整`)
  }

  async function load() {
    // 详情和 schema 一起请求，省得串行等两遍
    const [xiangQing, jieGuo] = await Promise.all([formApi.detail(formId), formApi.schema(formId)])

    detail.value = xiangQing
    revision.value = jieGuo.revision
    versionNo.value = jieGuo.versionNo ?? 1

    // 后端可能返回个空 schema，那就用默认的，不然下面到处判空
    const yuanShiSchema = jieGuo.schema as FormSchema | undefined
    if (yuanShiSchema && yuanShiSchema.fields) {
      schema.value = yuanShiSchema
    } else {
      schema.value = emptySchema()
    }

    // 老数据可能没这俩字段，补上，省得后面报错
    if (!schema.value.settings) {
      schema.value.settings = {}
    }
    if (!schema.value.layout) {
      schema.value.layout = {}
    }
  }

  async function save(): Promise<boolean> {
    saving.value = true
    try {
      const tiJiaoShuJu = {
        revision: revision.value,
        schema: schema.value,
        changeLog: '设计器保存'
      }
      const jieGuo = await formApi.saveSchema(formId, tiJiaoShuJu)
      revision.value = jieGuo.revision

      // 保存完重新拉一遍，保证本地和后端一致
      await load()

      ElMessage.success('已保存，草稿版本已更新')
      return true
    } catch (cuoWu: any) {
      // 40901 是版本冲突，这个得单独提示，不然用户一脸懵
      if (cuoWu?.code === 40901) {
        ElMessage.error('表单已被其他窗口修改，请刷新后重试')
      } else {
        ElMessage.error(cuoWu?.message || '保存失败')
      }
      return false
    } finally {
      saving.value = false
    }
  }

  async function check(): Promise<boolean> {
    const jieGuo = await formApi.validate(formId)
    const houDuanCuoWuLieBiao = jieGuo.errors ?? []

    // 只留 path 和 message，别的东西界面上也用不到
    const zhengLiHouDeLieBiao: { path: string; message: string }[] = []
    for (const yiTiaoCuoWu of houDuanCuoWuLieBiao) {
      zhengLiHouDeLieBiao.push({
        path: yiTiaoCuoWu.path,
        message: yiTiaoCuoWu.message
      })
    }
    issues.value = zhengLiHouDeLieBiao

    if (issues.value.length) {
      ElMessage.warning(`发现 ${issues.value.length} 个问题，请按提示修正`)
    } else {
      ElMessage.success('检查通过，可以发布')
    }
    return issues.value.length === 0
  }

  async function publish(payload: Record<string, any> = {}) {
    await formApi.publish(formId, payload)
    // 发布后版本号会变，得重新加载一下
    await load()
    ElMessage.success('发布成功，已生成新的不可变版本')
  }

  return {
    formId, schema, detail, revision, versionNo, selected, saving, issues, fields,
    fieldsRef: fields,
    getArray, getField, fieldLabel, addField, removeField, duplicateField, moveField,
    applyDrag, updateField, updateProps, addRule, updateRule, removeRule,
    applyGenerated, load, save, check, publish
  }
}

export type Designer = ReturnType<typeof useDesigner>

function defaultMessage(type: string, label: string): string {
  // 加规则的时候给个默认提示语，用户不填就用这个
  // 这些文案跟 ruleMessages.ts 里那份是一样的，别只改一边
  const moRenTiShiBiao: Record<string, string> = {
    required: `请填写${label}`,
    length: `${label}长度不符合要求`,
    numberRange: `${label}超出允许范围`,
    pattern: `${label}格式不正确`,
    email: '请输入正确的邮箱',
    phone: '请输入正确的手机号',
    idCard: '请输入正确的身份证号',
    url: '请输入正确的网址',
    postalCode: '请输入正确的邮编',
    dateRange: `${label}超出日期范围`,
    timeRange: `${label}超出时间范围`,
    fileType: '文件类型不支持',
    fileSize: '文件过大',
    fileCount: '文件数量不符合要求',
    unique: `${label}已被使用`,
    compare: `${label}与其他字段不一致`,
    expression: `${label}不满足计算条件`,
    asyncRemote: `${label}未通过远程校验`,
    custom: `${label}未通过自定义校验`
  }
  return moRenTiShiBiao[type] ?? `${label}校验未通过`
}
