/**
 * 前端校验引擎。
 *
 * 说白了这个文件干的事就是：把后端那份 FormSchema 里的规则 DSL 在浏览器里先跑一遍，
 * 让用户填的时候就能看到红字提示，不用等提交到后端才发现填错了。
 *
 * 有两点我得先说清楚：
 * 1. 后端还会再强制校验一遍的，这边只是提前反馈，别把它当成唯一防线。
 * 2. 规则 type 那些字符串是后端定死的，一个字母都不能动。我之前图省事改过一次
 *    大小写，结果前端静默不校验了，排查了半天，血的教训。
 */

export interface ValidationRule {
  id?: string
  type?: string
  message?: string
  severity?: string
  condition?: unknown
  trigger?: string[]
  [key: string]: unknown
}

export interface FieldSchema {
  id?: string
  key: string
  label?: string
  type?: string
  required?: boolean
  width?: number
  placeholder?: string
  description?: string
  defaultValue?: unknown
  props?: Record<string, any>
  validators?: ValidationRule[]
  showWhen?: unknown
  formula?: string
  ai?: Record<string, unknown>
  children?: FieldSchema[]
  [key: string]: unknown
}

export interface FormSchema {
  schemaVersion?: string
  formId?: number
  formCode?: string
  title?: string
  description?: string
  layout?: Record<string, unknown>
  settings?: Record<string, unknown>
  fields?: FieldSchema[]
}

export interface ValidationError {
  fieldKey: string
  rowPath?: string
  ruleId: string
  message: string
  severity: string
}

export type Values = Record<string, unknown>

// 下面这几个正则就是常见的格式校验，简单粗暴但够用
// 邮箱这个写得很宽松，只要求有 @ 和点，太严了反而把正常邮箱拦了
const EMAIL = /^[^\s@]+@[^\s@]+\.[^\s@]+$/
// 手机号就按国内 11 位来，1 开头，第二位 3-9
const PHONE = /^1[3-9]\d{9}$/
// 邮编 6 位纯数字
const POSTAL = /^\d{6}$/
// 身份证 18 位，最后一位可能是 X，大小写都认
const ID_CARD = /^\d{17}[\dXx]$/

export function isEmpty(value: unknown): boolean {
  // 空值判断，下面这几种情况我都算“空”
  if (value === null || value === undefined) {
    return true
  }

  // 字符串：全是空格也算空，不然用户敲几个空格就能绕过必填，这肯定不行
  if (typeof value === 'string') {
    return value.trim() === ''
  }

  // 数组：一个元素都没有就是空
  if (Array.isArray(value)) {
    return value.length === 0
  }

  // 对象：没有任何 key 也算空
  // 这里我没去递归看里面的值，够用了，别把简单事情搞复杂
  if (typeof value === 'object') {
    return Object.keys(value as object).length === 0
  }

  return false
}

function num(value: unknown): number | null {
  // 本来就是数字，直接返回
  if (typeof value === 'number') {
    return value
  }

  // 字符串的话得先看看是不是纯数字
  // 直接 Number('abc') 会得到 NaN，后面拿 NaN 去比较全是 false，特别容易看走眼
  if (typeof value === 'string') {
    const quKongGeHou = value.trim()
    if (/^-?\d+(\.\d+)?$/.test(quKongGeHou)) {
      return Number(value)
    }
  }

  return null
}

function equals(a: unknown, b: unknown): boolean {
  // 只要有一边是 null/undefined，就直接按严格相等比，别往下走了
  if (a === null || a === undefined || b === null || b === undefined) {
    return a === b
  }

  // 两边都能转成数字的话，就按数字比
  // 这样 '18' 和 18 算相等，不然表单里数字字段老是对不上
  const zuoBianShu = num(a)
  const youBianShu = num(b)
  if (zuoBianShu !== null && youBianShu !== null) {
    return zuoBianShu === youBianShu
  }

  // 布尔值单独照顾一下，'TRUE' 和 true 也得算相等
  if (typeof a === 'boolean' || typeof b === 'boolean') {
    const zuoBianWenBen = String(a).toLowerCase()
    const youBianWenBen = String(b).toLowerCase()
    return zuoBianWenBen === youBianWenBen
  }

  // 剩下的统一转字符串比
  return String(a) === String(b)
}

function toList(value: unknown): unknown[] {
  // 本来就是数组就原样返回
  if (Array.isArray(value)) {
    return value
  }

  // 空的话给个空数组，省得后面到处判空
  if (value === null || value === undefined) {
    return []
  }

  // 单个值包成只有一个元素的数组
  return [value]
}

export function compare(actual: unknown, operator: string, expected: unknown): boolean {
  // 操作符统一转小写，免得有人写 EQ、Eq 这种五花八门的
  const op = operator.toLowerCase()

  if (op === 'eq') {
    return equals(actual, expected)
  }

  if (op === 'ne') {
    return !equals(actual, expected)
  }

  // 大小比较这一组，先把两边都转成数字
  // 有一边转不了就直接判不通过，别硬比
  const daXiaoYunSuanFu = ['gt', 'gte', 'ge', 'lt', 'lte', 'le']
  if (daXiaoYunSuanFu.includes(op)) {
    const zuoBianZhi = num(actual)
    const youBianZhi = num(expected)
    if (zuoBianZhi === null || youBianZhi === null) {
      return false
    }

    if (op === 'gt') {
      return zuoBianZhi > youBianZhi
    }
    if (op === 'gte' || op === 'ge') {
      return zuoBianZhi >= youBianZhi
    }
    if (op === 'lt') {
      return zuoBianZhi < youBianZhi
    }
    return zuoBianZhi <= youBianZhi
  }

  // in / notin：expected 是候选列表，看看 actual 在不在里面
  if (op === 'in' || op === 'notin') {
    const houXuanLieBiao = toList(expected)
    let mingZhong = false
    for (const houXuan of houXuanLieBiao) {
      if (equals(houXuan, actual)) {
        mingZhong = true
        break
      }
    }
    if (op === 'in') {
      return mingZhong
    }
    return !mingZhong
  }

  // contains / notcontains：数组就一个一个比，普通值就转成字符串看包不包含
  if (op === 'contains' || op === 'notcontains') {
    let mingZhong = false
    if (Array.isArray(actual)) {
      for (const yuanSu of actual) {
        if (equals(yuanSu, expected)) {
          mingZhong = true
          break
        }
      }
    } else if (actual !== null && actual !== undefined) {
      const actualWenBen = String(actual)
      const expectedWenBen = String(expected)
      mingZhong = actualWenBen.includes(expectedWenBen)
    }
    if (op === 'contains') {
      return mingZhong
    }
    return !mingZhong
  }

  if (op === 'empty') {
    return isEmpty(actual)
  }

  if (op === 'notempty') {
    return !isEmpty(actual)
  }

  // between：expected 得是 [下限, 上限]，少一个都算配置有问题，直接不通过
  if (op === 'between') {
    const bianJieLieBiao = toList(expected)
    if (bianJieLieBiao.length < 2) {
      return false
    }
    const dangQianZhi = num(actual)
    const xiaXian = num(bianJieLieBiao[0])
    const shangXian = num(bianJieLieBiao[1])
    if (dangQianZhi === null || xiaXian === null || shangXian === null) {
      return false
    }
    return dangQianZhi >= xiaXian && dangQianZhi <= shangXian
  }

  // 不认识的操作符就当不通过，别乱猜，猜错了更麻烦
  return false
}

export function matchesCondition(condition: unknown, values: Values): boolean {
  // 没配条件就是永远成立，这个别搞反了
  if (condition === null || condition === undefined) {
    return true
  }

  // 数组的话，里面每个条件都得成立
  if (Array.isArray(condition)) {
    for (const ziTiaoJian of condition) {
      if (!matchesCondition(ziTiaoJian, values)) {
        return false
      }
    }
    return true
  }

  // 不是对象（比如传了个字符串数字进来）就当作没条件，直接放过
  if (typeof condition !== 'object') {
    return true
  }

  const tiaoJianDuiXiang = condition as Record<string, unknown>

  // 先看有没有嵌套的 conditions，这种是逻辑组
  const qianTaoTiaoJian = tiaoJianDuiXiang.conditions
  if (qianTaoTiaoJian !== undefined) {
    let tiaoJianLieBiao: unknown[] = []
    if (Array.isArray(qianTaoTiaoJian)) {
      tiaoJianLieBiao = qianTaoTiaoJian
    } else {
      tiaoJianLieBiao = [qianTaoTiaoJian]
    }

    const luoJi = String(tiaoJianDuiXiang.logic ?? 'AND').toUpperCase()

    // OR 是过一个就行，AND 是全都得过
    if (luoJi === 'OR') {
      for (const ziTiaoJian of tiaoJianLieBiao) {
        if (matchesCondition(ziTiaoJian, values)) {
          return true
        }
      }
      return false
    }

    for (const ziTiaoJian of tiaoJianLieBiao) {
      if (!matchesCondition(ziTiaoJian, values)) {
        return false
      }
    }
    return true
  }

  // 没有 field 的条件我不认识，当没条件处理
  const ziDuan = tiaoJianDuiXiang.field
  if (ziDuan === undefined) {
    return true
  }

  const ziDuanKey = String(ziDuan)
  const yunSuanFu = String(tiaoJianDuiXiang.operator ?? 'eq')
  return compare(values[ziDuanKey], yunSuanFu, tiaoJianDuiXiang.value)
}

function validExpression(expression: string, allowed: Set<string>): boolean {
  // 空表达式或者长得离谱的，直接判不合法
  // 1000 这个数是我随手定的，正常的公式根本用不到这么长
  if (!expression || expression.length > 1000) {
    return false
  }

  // 分号、大括号、反斜杠、各种引号，一律不许出现
  // 这一步就是把那些能拼出乱七八糟代码的东西先挡掉
  if (/[;{}\[\]\\'"`]/.test(expression)) {
    return false
  }

  // 函数调用也不行，比如 alert(...) 这种，想都别想
  if (/[A-Za-z_$][\w$]*\s*\(/.test(expression)) {
    return false
  }

  // 属性访问也堵掉，a.b 这种不给过
  if (/\.\s*[A-Za-z_$]/.test(expression)) {
    return false
  }

  // 白名单字符，除了这些其他都别想进来
  if (!/^[\w\s+\-*/%<>=!&|().,]+$/.test(expression)) {
    return false
  }

  // 最后再查一遍标识符，必须都是表单里真实存在的字段名
  const suoYouBiaoShiFu = expression.match(/[A-Za-z_$][\w$]*/g) ?? []
  for (const mingZi of suoYouBiaoShiFu) {
    if (!allowed.has(mingZi)) {
      return false
    }
  }

  return true
}

export function evaluateExpression(expression: string, values: Values, allowed: Set<string>): boolean {
  // 先过一遍白名单，不合法就别往下走了
  if (!validExpression(expression, allowed)) {
    throw new Error('表达式包含禁止的语法')
  }

  // 把允许的字段名摊平，函数参数就按这个顺序来
  const ziDuanMingLieBiao = [...allowed]
  const canShuLieBiao: unknown[] = []
  for (const ziDuanMing of ziDuanMingLieBiao) {
    canShuLieBiao.push(values[ziDuanMing])
  }

  // 这里用 new Function 是为了能算加减乘除这种表达式
  // 安全性前面 validExpression 已经把过一道了，别自己吓自己
  // eslint-disable-next-line no-new-func
  const zhiXingHanShu = new Function(...ziDuanMingLieBiao, `"use strict"; return (${expression});`)
  const jieGuo = zhiXingHanShu(...canShuLieBiao)

  // 只认布尔值，返回个 1 或者字符串都不行
  if (typeof jieGuo !== 'boolean') {
    throw new Error('表达式结果必须为布尔值')
  }
  return jieGuo
}

function validIdCard(value: string): boolean {
  // 先看格式，18 位、最后一位可能是 X
  if (!ID_CARD.test(value)) {
    return false
  }

  // 这串权重是国标里定死的，别改，改了就全错
  const quanZhong = [7, 9, 10, 5, 8, 4, 2, 1, 6, 3, 7, 9, 10, 5, 8, 4, 2]
  // 余数对应的校验码，也是固定的
  const jiaoYanMa = ['1', '0', 'X', '9', '8', '7', '6', '5', '4', '3', '2']

  let leiJiaHe = 0
  for (let i = 0; i < 17; i++) {
    leiJiaHe = leiJiaHe + Number(value[i]) * quanZhong[i]
  }

  const yuShu = leiJiaHe % 11
  const zhengQueJiaoYanMa = jiaoYanMa[yuShu]
  const shuRuDeZuiHouYiWei = value[17].toUpperCase()
  return zhengQueJiaoYanMa === shuRuDeZuiHouYiWei
}

function validUrl(value: string): boolean {
  try {
    const diZhi = new URL(value)
    if (diZhi.protocol === 'http:' || diZhi.protocol === 'https:') {
      return true
    }
    return false
  } catch {
    // new URL 抛错说明这玩意儿根本不是网址，直接不通过
    return false
  }
}

function asString(value: unknown): string {
  // null/undefined 统一变成空串
  // 不然 String(undefined) 会得到 'undefined'，那乐子就大了
  if (value === null || value === undefined) {
    return ''
  }
  return String(value)
}

export function validate(schema: FormSchema, values: Values): ValidationError[] {
  // 最后要返回的错误都攒在这个数组里
  const cuoWuLieBiao: ValidationError[] = []

  const ziDuanLieBiao = schema.fields ?? []

  // 表达式里能用的字段名白名单
  // 布局类字段不算，它们本来就没值，塞进去只会添乱
  const keYongZiDuanMing = new Set<string>()
  for (const ziDuan of ziDuanLieBiao) {
    if (ziDuan.type === 'group' || ziDuan.type === 'columns' || ziDuan.type === 'divider') {
      continue
    }
    keYongZiDuanMing.add(ziDuan.key)
  }

  for (const ziDuan of ziDuanLieBiao) {
    // 配了显示条件的，条件不满足就当这个字段不存在，直接跳过
    if (ziDuan.showWhen !== undefined) {
      if (!matchesCondition(ziDuan.showWhen, values)) {
        continue
      }
    }

    // 容器和纯展示的字段自己不校验，但要钻进去把子字段挨个校验一遍
    const shiBuJuZiDuan =
      ziDuan.type === 'group' ||
      ziDuan.type === 'columns' ||
      ziDuan.type === 'divider' ||
      ziDuan.type === 'paragraph' ||
      ziDuan.type === 'spacer'
    if (shiBuJuZiDuan) {
      if (ziDuan.children) {
        const ziCuoWuLieBiao = validate({ fields: ziDuan.children }, values)
        for (const yiTiaoCuoWu of ziCuoWuLieBiao) {
          cuoWuLieBiao.push(yiTiaoCuoWu)
        }
      }
      continue
    }

    // 把字段自己配的规则抄一份出来
    // 为啥要抄？因为下面可能要往前面塞一条必填规则，不能动原数组
    const guiZeLieBiao: ValidationRule[] = []
    if (ziDuan.validators) {
      for (const yiTiaoGuiZe of ziDuan.validators) {
        guiZeLieBiao.push(yiTiaoGuiZe)
      }
    }

    // required 是字段上的快捷开关，转成一条 required 规则塞到最前面
    // 这样后面走 switch 的时候就不用单独为它开分支了
    if (ziDuan.required) {
      const biTianGuiZe: ValidationRule = {
        id: `required_${ziDuan.key}`,
        type: 'required',
        severity: 'error',
        message: `${ziDuan.label ?? '此项'}为必填`
      }
      guiZeLieBiao.unshift(biTianGuiZe)
    }

    for (const guiZe of guiZeLieBiao) {
      // 没写 type 的规则就是废的，跳过
      if (!guiZe.type) {
        continue
      }

      // 规则自己的生效条件不满足，也跳过
      if (!matchesCondition(guiZe.condition, values)) {
        continue
      }

      const yanZhongChengDu = String(guiZe.severity ?? 'error').toLowerCase()
      const dangQianZhi = values[ziDuan.key]

      // 先默认通过，下面哪个分支发现不满足再改成 false
      let tongGuo = true

      try {
        switch (guiZe.type) {
          case 'required': {
            tongGuo = !isEmpty(dangQianZhi)
            break
          }

          case 'length': {
            // 不是字符串就没法量长度，维持默认通过
            // 这里我一开始想返回 false 的，后来想想数字字段本来就不该配 length，还是别误伤
            if (typeof dangQianZhi !== 'string') {
              break
            }
            // 用 Array.from 是为了中文和 emoji 也算一个字，别用 .length 直接数
            const ziFuLieBiao = Array.from(dangQianZhi)
            const changDu = ziFuLieBiao.length
            const zuiXiaoChangDu = Number(guiZe.min ?? 0)
            const zuiDaChangDu = Number(guiZe.max ?? Number.MAX_SAFE_INTEGER)
            tongGuo = changDu >= zuiXiaoChangDu && changDu <= zuiDaChangDu
            break
          }

          case 'numberRange': {
            const dangQianShu = num(dangQianZhi)
            tongGuo = dangQianShu !== null

            if (tongGuo && guiZe.min !== undefined) {
              const zuiXiaoZhi = Number(guiZe.min)
              if (dangQianShu === null) {
                tongGuo = false
              } else {
                tongGuo = dangQianShu >= zuiXiaoZhi
              }
            }

            if (tongGuo && guiZe.max !== undefined) {
              const zuiDaZhi = Number(guiZe.max)
              if (dangQianShu === null) {
                tongGuo = false
              } else {
                tongGuo = dangQianShu <= zuiDaZhi
              }
            }

            if (tongGuo && guiZe.precision !== undefined) {
              // 小数点后面有几位，超了就不让过
              const wenBenZhi = asString(dangQianZhi)
              const anDianFenKai = wenBenZhi.split('.')
              let xiaoShuWeiShu = 0
              if (anDianFenKai.length > 1) {
                xiaoShuWeiShu = anDianFenKai[1].length
              }
              tongGuo = xiaoShuWeiShu <= Number(guiZe.precision)
            }
            break
          }

          case 'pattern': {
            // pattern 没配或者配错了类型，这条规则就当没有
            if (typeof guiZe.pattern !== 'string') {
              break
            }
            const zhengZeYuan = guiZe.pattern

            // flags 可能是 'i,g' 这种写法，拆开去空格再拼回去
            const flagsWenBen = String(guiZe.flags ?? '')
            const flagsLieBiao = flagsWenBen.split(',')
            let flagsPinJieHou = ''
            for (const yiGeFlag of flagsLieBiao) {
              if (yiGeFlag) {
                flagsPinJieHou = flagsPinJieHou + yiGeFlag.trim()
              }
            }

            const zhengZeDuiXiang = new RegExp(zhengZeYuan, flagsPinJieHou)
            tongGuo = zhengZeDuiXiang.test(asString(dangQianZhi))
            break
          }

          case 'email': {
            // 空值不归这条规则管，必填是 required 的事
            if (isEmpty(dangQianZhi)) {
              tongGuo = true
            } else {
              tongGuo = EMAIL.test(asString(dangQianZhi))
            }
            break
          }

          case 'phone': {
            if (isEmpty(dangQianZhi)) {
              tongGuo = true
            } else {
              tongGuo = PHONE.test(asString(dangQianZhi))
            }
            break
          }

          case 'idCard': {
            if (isEmpty(dangQianZhi)) {
              tongGuo = true
            } else {
              tongGuo = validIdCard(asString(dangQianZhi))
            }
            break
          }

          case 'url': {
            if (isEmpty(dangQianZhi)) {
              tongGuo = true
            } else {
              tongGuo = validUrl(asString(dangQianZhi))
            }
            break
          }

          case 'postalCode': {
            if (isEmpty(dangQianZhi)) {
              tongGuo = true
            } else {
              tongGuo = POSTAL.test(asString(dangQianZhi))
            }
            break
          }

          case 'dateRange': {
            if (isEmpty(dangQianZhi)) {
              break
            }
            const riQiWenBen = asString(dangQianZhi)
            // 只填了日期没填时间的，给它补个零点，不然 Date.parse 有些浏览器认不出来
            let yongYuJieXi = riQiWenBen
            if (riQiWenBen.length === 10) {
              yongYuJieXi = `${riQiWenBen}T00:00:00`
            }
            const dangQianShiJian = Date.parse(yongYuJieXi)
            tongGuo = !Number.isNaN(dangQianShiJian)

            if (tongGuo && guiZe.min) {
              tongGuo = dangQianShiJian >= Date.parse(asString(guiZe.min))
            }
            if (tongGuo && guiZe.max) {
              tongGuo = dangQianShiJian <= Date.parse(asString(guiZe.max))
            }
            break
          }

          case 'timeRange': {
            if (isEmpty(dangQianZhi)) {
              break
            }
            const shiJianWenBen = asString(dangQianZhi)
            // 只填到分钟的补上秒，这样字符串比较才不会出错
            let biJiaoWenBen = shiJianWenBen
            if (shiJianWenBen.length === 5) {
              biJiaoWenBen = `${shiJianWenBen}:00`
            }

            tongGuo = /^\d{2}:\d{2}(:\d{2})?$/.test(biJiaoWenBen)

            if (tongGuo && guiZe.min) {
              const zuiXiaoWenBen = asString(guiZe.min)
              let zuiXiaoBiJiao = zuiXiaoWenBen
              if (zuiXiaoWenBen.length === 5) {
                zuiXiaoBiJiao = `${zuiXiaoWenBen}:00`
              }
              tongGuo = biJiaoWenBen >= zuiXiaoBiJiao
            }

            if (tongGuo && guiZe.max) {
              const zuiDaWenBen = asString(guiZe.max)
              let zuiDaBiJiao = zuiDaWenBen
              if (zuiDaWenBen.length === 5) {
                zuiDaBiJiao = `${zuiDaWenBen}:00`
              }
              tongGuo = biJiaoWenBen <= zuiDaBiJiao
            }
            break
          }

          case 'fileType': {
            if (isEmpty(dangQianZhi)) {
              break
            }

            // 允许的扩展名，可能是 '.pdf,.doc' 这种一串
            const kuoZhanMingWenBen = String(guiZe.extensions ?? '')
            const kuoZhanMingLieBiao: string[] = []
            for (const yiGeKuoZhan of kuoZhanMingWenBen.split(',')) {
              const quKongGeHou = yiGeKuoZhan.trim().toLowerCase()
              if (quKongGeHou) {
                kuoZhanMingLieBiao.push(quKongGeHou)
              }
            }
            // 一个扩展名都没配，那这条规则没法执行，放过
            if (kuoZhanMingLieBiao.length === 0) {
              break
            }

            const wenJianLieBiao = toList(dangQianZhi)
            tongGuo = true
            for (const wenJian of wenJianLieBiao) {
              // 附件可能是对象，也可能就是个文件名字符串，两种都得认
              let wenJianDuiXiang: Record<string, unknown>
              if (typeof wenJian === 'object' && wenJian !== null) {
                wenJianDuiXiang = wenJian as Record<string, unknown>
              } else {
                wenJianDuiXiang = { name: String(wenJian) }
              }

              const wenJianMing = String(wenJianDuiXiang.name ?? '')
              const mingZiFenDuan = wenJianMing.split('.')
              const zuiHouYiDuan = mingZiFenDuan.pop()
              let wenJianKuoZhan = ''
              if (zuiHouYiDuan !== undefined) {
                wenJianKuoZhan = zuiHouYiDuan.toLowerCase()
              }

              if (!kuoZhanMingLieBiao.includes(wenJianKuoZhan)) {
                tongGuo = false
                break
              }
            }
            break
          }

          case 'fileSize': {
            if (isEmpty(dangQianZhi)) {
              break
            }
            const zuiDaDaXiao = Number(guiZe.max ?? Number.MAX_SAFE_INTEGER)
            const wenJianLieBiao = toList(dangQianZhi)
            tongGuo = true
            for (const wenJian of wenJianLieBiao) {
              let wenJianDaXiao = 0
              if (typeof wenJian === 'object' && wenJian !== null) {
                const wenJianDuiXiang = wenJian as Record<string, unknown>
                wenJianDaXiao = Number(wenJianDuiXiang.size ?? 0)
              }
              if (wenJianDaXiao > zuiDaDaXiao) {
                tongGuo = false
                break
              }
            }
            break
          }

          case 'fileCount': {
            if (isEmpty(dangQianZhi)) {
              break
            }
            const wenJianShuLiang = toList(dangQianZhi).length
            const zuiShaoShuLiang = Number(guiZe.min ?? 0)
            const zuiDuoShuLiang = Number(guiZe.max ?? Number.MAX_SAFE_INTEGER)
            tongGuo = wenJianShuLiang >= zuiShaoShuLiang && wenJianShuLiang <= zuiDuoShuLiang
            break
          }

          case 'compare': {
            // 没配对比字段的话没法比，放过
            if (!guiZe.field) {
              break
            }
            const duiBiZiDuanKey = String(guiZe.field)
            const duiBiYunSuanFu = String(guiZe.operator ?? 'eq')
            const duiBiZhi = values[duiBiZiDuanKey]
            tongGuo = compare(dangQianZhi, duiBiYunSuanFu, duiBiZhi)
            break
          }

          case 'expression': {
            const biaoDaShiWenBen = String(guiZe.expression ?? '')
            tongGuo = evaluateExpression(biaoDaShiWenBen, values, keYongZiDuanMing)
            break
          }

          case 'unique':
          case 'asyncRemote': {
            // 这俩得问后端，前端不重复请求，等提交让服务端复核
            break
          }

          case 'custom': {
            tongGuo = true
            break
          }

          default: {
            // 不认识的规则类型就当没看见，别把表单卡死
            break
          }
        }
      } catch {
        // 规则本身写坏了（正则非法、表达式报错之类），就当不通过
        // 宁可多拦一次，也别让脏数据溜过去
        tongGuo = false
      }

      if (!tongGuo) {
        let cuoWuXiaoXi = String(guiZe.message ?? '校验未通过')

        // 消息里的 {label}、{field} 还有规则自己带的参数，都得替换掉
        cuoWuXiaoXi = cuoWuXiaoXi.replace(/\{(\w+)\}/g, (_zhengTiaoPiPei, zhanWeiMing: string) => {
          if (zhanWeiMing === 'label') {
            return ziDuan.label ?? ''
          }
          if (zhanWeiMing === 'field') {
            return ziDuan.key
          }
          const guiZeCanShu = guiZe[zhanWeiMing]
          if (guiZeCanShu === undefined) {
            return ''
          }
          return String(guiZeCanShu)
        })

        const yiTiaoCuoWu: ValidationError = {
          fieldKey: ziDuan.key,
          ruleId: String(guiZe.id ?? guiZe.type),
          message: cuoWuXiaoXi,
          severity: yanZhongChengDu
        }
        cuoWuLieBiao.push(yiTiaoCuoWu)
      }
    }
  }

  return cuoWuLieBiao
}

export function hasBlockingErrors(errors: ValidationError[]): boolean {
  // 只要有不是 warning 的，就算挡住了，不让提交
  for (const yiTiaoCuoWu of errors) {
    if (yiTiaoCuoWu.severity !== 'warning') {
      return true
    }
  }
  return false
}
