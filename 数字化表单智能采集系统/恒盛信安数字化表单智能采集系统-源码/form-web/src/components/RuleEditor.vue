<template>
  <div v-if="field" class="rules">
    <div class="section-head">
      <span class="strong">校验规则</span>
      <el-button size="small" type="primary" plain @click="showPicker = !showPicker">
        {{ showPicker ? '收起' : '添加规则' }}
      </el-button>
    </div>

    <div v-if="showPicker" class="rule-picker">
      <div v-for="r in ruleTypes" :key="r.value" class="picker-item" @click="pick(r.value)">{{ r.label }}</div>
    </div>

    <div v-if="!field.validators?.length" class="empty small">暂无规则，点击「添加规则」为字段设置校验</div>

    <div v-for="(rule, index) in field.validators" :key="rule.id || index" class="rule-card">
      <div class="rule-head">
        <el-select :model-value="rule.type" size="small" @update:model-value="(v: any) => changeType(index, String(v))">
          <el-option v-for="r in ruleTypes" :key="r.value" :label="r.label" :value="r.value" />
        </el-select>
        <el-select :model-value="rule.severity || 'error'" size="small" class="severity"
          @update:model-value="(v: any) => update(index, { severity: String(v) })">
          <el-option label="阻断提交" value="error" />
          <el-option label="仅提醒" value="warning" />
        </el-select>
        <el-button link type="danger" size="small" @click="designer.removeRule(path, index)">删除</el-button>
      </div>

      <el-input class="mt8" size="small" :model-value="rule.message || ''" placeholder="提示文案（用户看到的话）"
        @update:model-value="(v: any) => update(index, { message: String(v) })" />

      <div class="params mt8">
        <template v-if="rule.type === 'length'">
          <el-input-number size="small" :model-value="num(rule.min)" placeholder="最少" :min="0"
            @update:model-value="(v: any) => update(index, { min: v })" />
          <span class="muted">~</span>
          <el-input-number size="small" :model-value="num(rule.max)" placeholder="最多" :min="0"
            @update:model-value="(v: any) => update(index, { max: v })" />
          <span class="small muted">字符</span>
        </template>
        <template v-else-if="rule.type === 'numberRange'">
          <el-input-number size="small" :model-value="num(rule.min)" placeholder="最小值"
            @update:model-value="(v: any) => update(index, { min: v })" />
          <el-input-number size="small" :model-value="num(rule.max)" placeholder="最大值"
            @update:model-value="(v: any) => update(index, { max: v })" />
          <el-input-number size="small" :model-value="num(rule.precision)" placeholder="小数位" :min="0" :max="6"
            @update:model-value="(v: any) => update(index, { precision: v })" />
        </template>
        <template v-else-if="rule.type === 'pattern'">
          <el-input size="small" :model-value="str(rule.pattern)" placeholder="正则表达式，如 ^1[3-9]\\d{9}$"
            @update:model-value="(v: any) => update(index, { pattern: String(v) })" />
        </template>
        <template v-else-if="rule.type === 'dateRange'">
          <el-input size="small" :model-value="str(rule.min)" placeholder="最早日期 YYYY-MM-DD"
            @update:model-value="(v: any) => update(index, { min: String(v) })" />
          <el-input size="small" :model-value="str(rule.max)" placeholder="最晚日期或 today"
            @update:model-value="(v: any) => update(index, { max: String(v) })" />
          <el-input-number size="small" :model-value="num(rule.maxSpan)" placeholder="最大跨度(天)" :min="0"
            @update:model-value="(v: any) => update(index, { maxSpan: v })" />
        </template>
        <template v-else-if="rule.type === 'timeRange'">
          <el-input size="small" :model-value="str(rule.min)" placeholder="最早 08:00"
            @update:model-value="(v: any) => update(index, { min: String(v) })" />
          <el-input size="small" :model-value="str(rule.max)" placeholder="最晚 18:00"
            @update:model-value="(v: any) => update(index, { max: String(v) })" />
        </template>
        <template v-else-if="rule.type === 'fileType'">
          <el-input size="small" :model-value="str(rule.extensions)" placeholder="允许扩展名，逗号分隔：pdf,jpg,png"
            @update:model-value="(v: any) => update(index, { extensions: String(v) })" />
        </template>
        <template v-else-if="rule.type === 'fileSize'">
          <el-input-number size="small" :model-value="mb(rule.max)" placeholder="单文件最大 MB" :min="1"
            @update:model-value="(v: any) => update(index, { max: Number(v) * 1024 * 1024 })" />
        </template>
        <template v-else-if="rule.type === 'fileCount'">
          <el-input-number size="small" :model-value="num(rule.min)" placeholder="最少个数" :min="0"
            @update:model-value="(v: any) => update(index, { min: v })" />
          <el-input-number size="small" :model-value="num(rule.max)" placeholder="最多个数" :min="0"
            @update:model-value="(v: any) => update(index, { max: v })" />
        </template>
        <template v-else-if="rule.type === 'compare'">
          <el-select size="small" :model-value="str(rule.field)" placeholder="与哪个字段比较" filterable
            @update:model-value="(v: any) => update(index, { field: String(v) })">
            <el-option v-for="key in allKeys" :key="key" :label="key" :value="key" />
          </el-select>
          <el-select size="small" :model-value="str(rule.operator) || 'gte'" @update:model-value="(v: any) => update(index, { operator: String(v) })">
            <el-option v-for="op in compareOps" :key="op.value" :label="op.label" :value="op.value" />
          </el-select>
        </template>
        <template v-else-if="rule.type === 'expression'">
          <el-input size="small" :model-value="str(rule.expression)" placeholder="如 amount <= budget * 0.8"
            @update:model-value="(v: any) => update(index, { expression: String(v) })" />
          <el-input size="small" :model-value="str(rule.fields)" placeholder="引用字段，逗号分隔：amount,budget"
            @update:model-value="(v: any) => update(index, { fields: String(v).split(',').map(s => s.trim()).filter(Boolean) })" />
        </template>
        <template v-else-if="rule.type === 'asyncRemote'">
          <el-input size="small" :model-value="str(rule.url)" placeholder="校验地址"
            @update:model-value="(v: any) => update(index, { url: String(v) })" />
        </template>
        <template v-else-if="rule.type === 'custom'">
          <el-input size="small" :model-value="str(rule.validatorId)" placeholder="自定义校验器 ID"
            @update:model-value="(v: any) => update(index, { validatorId: String(v) })" />
        </template>
        <template v-else>
          <div class="small muted">该规则无需额外参数</div>
        </template>
      </div>

      <div class="condition mt8">
        <div class="row">
          <el-switch :model-value="!!rule.condition" size="small"
            @update:model-value="(v: any) => toggleCondition(index, Boolean(v))" />
          <span class="small">仅当满足条件时才校验</span>
        </div>
        <div v-if="rule.condition" class="row mt8">
          <el-select size="small" :model-value="String((rule.condition as any).logic || 'AND')" class="logic"
            @update:model-value="(v: any) => updateCondition(index, { logic: String(v) })">
            <el-option label="全部满足" value="AND" />
            <el-option label="任一满足" value="OR" />
          </el-select>
          <el-select size="small" :model-value="String(cond(rule).field || '')" placeholder="字段" filterable class="cond-field"
            @update:model-value="(v: any) => updateConditionItem(index, { field: String(v) })">
            <el-option v-for="key in allKeys" :key="key" :label="key" :value="key" />
          </el-select>
          <el-select size="small" :model-value="String(cond(rule).operator || 'eq')" class="cond-op"
            @update:model-value="(v: any) => updateConditionItem(index, { operator: String(v) })">
            <el-option v-for="op in operators" :key="op.value" :label="op.label" :value="op.value" />
          </el-select>
          <el-input size="small" :model-value="condValue(cond(rule).value)" placeholder="值"
            @update:model-value="(v: any) => updateConditionItem(index, { value: parseCondValue(v) })" />
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
// 校验规则编辑器。左边点哪个字段，这里就显示哪个字段的规则。
// 我写的时候把能拆的步骤全拆开了，看着是有点啰嗦，但以后改起来好找。
import { computed, ref } from 'vue'
import type { ValidationRule } from '@/validation/engine'
import type { Designer } from '@/designer/useDesigner'
import { CONDITION_OPERATORS, RULE_TYPES } from '@/designer/fieldDefs'
import { defaultRuleMessage } from '@/designer/ruleMessages'

// 下面这几个名字模板里都在用，别手贱改，改了页面直接白屏
const props = defineProps<{ designer: Designer; path: string }>()
const ruleTypes = RULE_TYPES
const showPicker = ref(false)
const operators = CONDITION_OPERATORS

// 我一开始偷懒，直接把 CONDITION_OPERATORS 整个丢给“跨字段比较”用，
// 结果下拉里冒出来“为空”“不为空”，这玩意儿拿头去比较啊……
// 所以还是老老实实筛一遍，只留能比较的操作符
const compareOps = CONDITION_OPERATORS.filter((caoZuo) => {
  const keYongCaoZuo = ['eq', 'ne', 'gt', 'ge', 'lt', 'le', 'in', 'notIn', 'contains']
  return keYongCaoZuo.includes(caoZuo.value)
})

// 当前正在编辑的字段。path 是属性面板传进来的，类似 "0.2" 这种下标路径
const field = computed(() => props.designer.getField(props.path))

// 把所有字段的 key 都捞出来，给“跨字段比较”和“条件校验”的下拉用
// 这里必须递归，因为分组、多列这些容器里面还套着字段，只遍历第一层会漏
const allKeys = computed(() => {
  const suoYouKey: string[] = []

  const zouYiBian = (lieBiao: any[]) => {
    for (let i = 0; i < lieBiao.length; i++) {
      const dangQianZiDuan = lieBiao[i]
      if (dangQianZiDuan.key) {
        suoYouKey.push(String(dangQianZiDuan.key))
      }
      // 有子字段就继续往下钻，别偷懒
      if (dangQianZiDuan.children) {
        zouYiBian(dangQianZiDuan.children)
      }
    }
  }

  const dingJiZiDuan = props.designer.schema.value.fields || []
  zouYiBian(dingJiZiDuan)
  return suoYouKey
})

// 点规则类型，加完顺手把选择面板收起来
// 不收的话下面参数一大坨，还得手动点一次“收起”，烦
function pick(leiXing: string) {
  add(leiXing)
  showPicker.value = false
}

// 新增规则，顺便补一条默认提示语
// 不补的话新规则的 message 是空的，用户保存完才发现提示是空白，很尴尬
function add(leiXing: string) {
  props.designer.addRule(props.path, leiXing)

  let guiZeLieBiao: ValidationRule[] | undefined = undefined
  if (field.value) {
    guiZeLieBiao = field.value.validators
  }

  let zuiHouYiTiao: ValidationRule | undefined = undefined
  if (guiZeLieBiao && guiZeLieBiao.length > 0) {
    zuiHouYiTiao = guiZeLieBiao[guiZeLieBiao.length - 1]
  }

  if (zuiHouYiTiao && !zuiHouYiTiao.message) {
    let ziDuanMing = '该字段'
    if (field.value && field.value.label) {
      ziDuanMing = field.value.label
    }
    zuiHouYiTiao.message = defaultRuleMessage(leiXing, ziDuanMing)
  }
}

// 切换规则类型的时候，原来的提示语就不合适了，得重新生成一条
// 比如从“必填”改成“邮箱格式”，还留着“请填写xxx”就很怪
function changeType(xuHao: number, leiXing: string) {
  props.designer.updateRule(props.path, xuHao, { type: leiXing })

  let guiZeLieBiao: ValidationRule[] | undefined = undefined
  if (field.value) {
    guiZeLieBiao = field.value.validators
  }

  let dangQianGuiZe: ValidationRule | undefined = undefined
  if (guiZeLieBiao) {
    dangQianGuiZe = guiZeLieBiao[xuHao]
  }

  if (dangQianGuiZe) {
    let ziDuanMing = '该字段'
    if (field.value && field.value.label) {
      ziDuanMing = field.value.label
    }
    dangQianGuiZe.message = defaultRuleMessage(leiXing, ziDuanMing)
  }
}

// 所有参数修改最后都走这里，别每个输入框各写一套，不然以后加字段要改一堆地方
function update(xuHao: number, xiuGai: Partial<ValidationRule>) {
  props.designer.updateRule(props.path, xuHao, xiuGai)
}

// el-input-number 传进来的值有时候是 null，直接 Number(null) 会变成 0，
// 界面上就莫名其妙多出个 0，所以空值统一返回 undefined
function num(zhi: any) {
  if (zhi == null) {
    return undefined
  } else {
    return Number(zhi)
  }
}

// 字符串框统一走这里，避免 null 被显示成 "null" 四个字母
function str(zhi: any) {
  if (zhi == null) {
    return ''
  } else {
    return String(zhi)
  }
}

// 文件大小存的是字节，界面上按 MB 显示
// 这里四舍五入一下，不然会显示成 1.0000001 这种鬼东西
function mb(zhi: any) {
  if (!zhi) {
    return undefined
  }
  const ziJieShu = Number(zhi)
  const mbShu = ziJieShu / 1024 / 1024
  return Math.round(mbShu)
}

// 条件校验现在只支持一个条件，先取第一条
// 产品说多条件以后再说，所以这里先不搞那么复杂
function cond(guiZe: ValidationRule) {
  const tiaoJianDuiXiang = guiZe.condition as any
  if (!tiaoJianDuiXiang) {
    return {}
  }
  const tiaoJianLieBiao = tiaoJianDuiXiang.conditions
  if (tiaoJianLieBiao && tiaoJianLieBiao[0]) {
    return tiaoJianLieBiao[0]
  }
  return {}
}

// 条件值是数组的时候（比如“属于列表”），用逗号拼起来显示
function condValue(zhi: any) {
  if (Array.isArray(zhi)) {
    return zhi.join(',')
  }
  if (zhi === null || zhi === undefined) {
    return ''
  }
  return String(zhi)
}

// 反过来，用户输入逗号就拆成数组，没逗号就还是字符串
// 这里没做太复杂的转义，够用就行，真有特殊需求再改
function parseCondValue(zhi: string) {
  if (!zhi.includes(',')) {
    return zhi
  }
  const chaiKaiDeZhi = zhi.split(',')
  const jieGuo: string[] = []
  for (let i = 0; i < chaiKaiDeZhi.length; i++) {
    jieGuo.push(chaiKaiDeZhi[i].trim())
  }
  return jieGuo
}

// 改“全部满足 / 任一满足”这种条件本身的属性
function updateCondition(xuHao: number, xiuGai: Record<string, any>) {
  let dangQianZiDuan = field.value
  if (!dangQianZiDuan) {
    return
  }
  let guiZeLieBiao = dangQianZiDuan.validators
  if (!guiZeLieBiao) {
    return
  }
  const dangQianGuiZe = guiZeLieBiao[xuHao]
  if (!dangQianGuiZe) {
    return
  }

  let jiuTiaoJian = dangQianGuiZe.condition as any
  let xinTiaoJian: Record<string, any> = {}
  if (jiuTiaoJian) {
    xinTiaoJian = { ...jiuTiaoJian }
  }

  // 这里没用 Object.assign，是因为我总觉得它会把原对象改掉，
  // 其实用也行，但拆开写我自己看着踏实
  const yaoGaiDeKey = Object.keys(xiuGai)
  for (let i = 0; i < yaoGaiDeKey.length; i++) {
    const yiGeKey = yaoGaiDeKey[i]
    xinTiaoJian[yiGeKey] = xiuGai[yiGeKey]
  }

  props.designer.updateRule(props.path, xuHao, { condition: xinTiaoJian })
}

// 改具体某个条件（字段、操作符、值）
function updateConditionItem(xuHao: number, xiuGai: Record<string, any>) {
  let dangQianZiDuan = field.value
  if (!dangQianZiDuan) {
    return
  }
  let guiZeLieBiao = dangQianZiDuan.validators
  if (!guiZeLieBiao) {
    return
  }
  const dangQianGuiZe = guiZeLieBiao[xuHao]
  if (!dangQianGuiZe) {
    return
  }

  let tiaoJian: any = dangQianGuiZe.condition
  if (!tiaoJian) {
    // 没有条件就造一个空的，字段先留空，让用户自己选
    tiaoJian = { logic: 'AND', conditions: [{ field: '', operator: 'eq', value: '' }] }
  }

  let jiuTiaoJian: any = {}
  if (tiaoJian.conditions && tiaoJian.conditions[0]) {
    jiuTiaoJian = tiaoJian.conditions[0]
  }

  const xinTiaoJian: Record<string, any> = { ...jiuTiaoJian }
  const yaoGaiDeKey = Object.keys(xiuGai)
  for (let i = 0; i < yaoGaiDeKey.length; i++) {
    const yiGeKey = yaoGaiDeKey[i]
    xinTiaoJian[yiGeKey] = xiuGai[yiGeKey]
  }

  // 只保留第一个条件，多了也不看，跟上面 cond() 对应
  tiaoJian.conditions = [xinTiaoJian]
  props.designer.updateRule(props.path, xuHao, { condition: tiaoJian })
}

// 打开条件校验的时候给个默认字段，不然下拉是空的，用户还得自己点一下
function toggleCondition(xuHao: number, kaiQi: boolean) {
  let xinTiaoJian: any = undefined
  if (kaiQi) {
    let moRenZiDuan = ''
    if (allKeys.value.length > 0) {
      moRenZiDuan = allKeys.value[0]
    }
    xinTiaoJian = {
      logic: 'AND',
      conditions: [{ field: moRenZiDuan, operator: 'eq', value: '' }]
    }
  } else {
    xinTiaoJian = undefined
  }
  props.designer.updateRule(props.path, xuHao, { condition: xinTiaoJian })
}
</script>

<style scoped>
.rule-picker {
  display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 5px;
  max-height: 220px; overflow: auto; padding: 8px;
  border: 1px solid var(--line); border-radius: 8px; background: #fff; margin-bottom: 10px;
}
.picker-item {
  padding: 6px 4px; border: 1px solid var(--line); border-radius: 6px;
  font-size: 12px; text-align: center; cursor: pointer; background: #fff;
}
.picker-item:hover { border-color: var(--brand); color: var(--brand); background: #f8fbff; }
.section-head { display: flex; align-items: center; justify-content: space-between; margin-bottom: 8px; }
.rule-card { border: 1px solid var(--line); border-radius: 8px; padding: 10px; margin-bottom: 8px; background: #fcfdff; }
.rule-head { display: flex; gap: 6px; align-items: center; }
.rule-head .el-select:first-child { width: 130px; }
.rule-head .severity { width: 108px; }
.params { display: flex; flex-wrap: wrap; gap: 6px; align-items: center; }
.params :deep(.el-input) { width: 170px; }
.params :deep(.el-input-number) { width: 124px; }
.condition { border-top: 1px dashed var(--line); padding-top: 8px; }
.logic { width: 110px; }
.cond-field { width: 130px; }
.cond-op { width: 110px; }
.condition :deep(.el-input) { width: 130px; }
</style>
