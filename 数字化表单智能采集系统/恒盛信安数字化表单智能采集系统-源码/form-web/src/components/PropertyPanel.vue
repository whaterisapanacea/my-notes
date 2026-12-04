<template>
  <div class="property-panel">
    <div v-if="!field" class="empty">
      <el-icon :size="28"><Pointer /></el-icon>
      <div class="mt8">点击左侧画布中的字段<br />在这里修改它的属性</div>
    </div>

    <template v-else>
      <div class="panel-head">
        <div>
          <div class="strong">{{ field.label || field.key }}</div>
          <div class="small muted">{{ typeName(field.type) }} · {{ field.key }}</div>
        </div>
        <el-tag size="small" type="primary" effect="plain">{{ field.type }}</el-tag>
      </div>

      <div class="section-title">基础信息</div>
      <div class="form-grid">
        <label>字段名称</label>
        <el-input size="small" :model-value="field.label || ''" placeholder="用户看到的名称"
          @update:model-value="(v: any) => patch({ label: String(v) })" />
        <label>字段标识</label>
        <el-input size="small" :model-value="field.key || ''" placeholder="英文或拼音，提交后存数据用"
          @update:model-value="(v: any) => patch({ key: String(v).replace(/[^A-Za-z0-9_]/g, '') })" />
        <label>占位提示</label>
        <el-input size="small" :model-value="field.placeholder || ''" placeholder="输入提示文字"
          @update:model-value="(v: any) => patch({ placeholder: String(v) })" />
        <label>字段说明</label>
        <el-input size="small" :model-value="field.description || ''" placeholder="补充说明（可选）"
          @update:model-value="(v: any) => patch({ description: String(v) })" />
      </div>

      <div class="row mt16">
        <span class="small strong">必填</span>
        <el-switch :model-value="!!field.required" size="small"
          @update:model-value="(v: any) => patch({ required: Boolean(v) })" />
        <span class="spacer" />
        <span class="small strong">宽度</span>
        <el-slider class="width-slider" :model-value="Number(field.width || 24)" :min="6" :max="24" :step="6"
          @update:model-value="(v: any) => patch({ width: Number(v) })" />
      </div>

      <template v-if="hasOptions">
        <div class="section-title">选项设置</div>
        <div v-for="(opt, i) in options" :key="i" class="row mb8">
          <el-input size="small" :model-value="opt.label" placeholder="显示文字"
            @update:model-value="(v: any) => updateOption(i, 'label', String(v))" />
          <el-input size="small" :model-value="String(opt.value)" placeholder="选项值"
            @update:model-value="(v: any) => updateOption(i, 'value', String(v))" />
          <el-button link type="danger" size="small" @click="removeOption(i)">删</el-button>
        </div>
        <el-button size="small" plain @click="addOption">+ 添加选项</el-button>
        <el-button size="small" plain @click="applyYesNo">套用「是/否」</el-button>
      </template>

      <div v-if="isNumberLike" class="section-title">数值设置</div>
      <div v-if="isNumberLike" class="form-grid">
        <label>最小值</label>
        <el-input-number size="small" :model-value="numProp('min')" @update:model-value="(v: any) => setProp('min', v)" />
        <label>最大值</label>
        <el-input-number size="small" :model-value="numProp('max')" @update:model-value="(v: any) => setProp('max', v)" />
        <label>小数位</label>
        <el-input-number size="small" :model-value="numProp('precision', 0)" :min="0" :max="6"
          @update:model-value="(v: any) => setProp('precision', v)" />
      </div>

      <div v-if="field.type === 'upload' || field.type === 'image'" class="section-title">附件设置</div>
      <div v-if="field.type === 'upload' || field.type === 'image'" class="form-grid">
        <label>允许格式</label>
        <el-input size="small" :model-value="strProp('accept')" @update:model-value="(v: any) => setProp('accept', String(v))" />
        <label>单文件 MB</label>
        <el-input-number size="small" :model-value="numProp('maxSizeMb', 10)" :min="1"
          @update:model-value="(v: any) => setProp('maxSizeMb', v)" />
        <label>最多数量</label>
        <el-input-number size="small" :model-value="numProp('maxCount', 3)" :min="1"
          @update:model-value="(v: any) => setProp('maxCount', v)" />
      </div>

      <div v-if="field.type === 'textarea'" class="section-title">文本设置</div>
      <div v-if="field.type === 'textarea'" class="form-grid">
        <label>行数</label>
        <el-input-number size="small" :model-value="numProp('rows', 4)" :min="2" :max="20"
          @update:model-value="(v: any) => setProp('rows', v)" />
        <label>最多字数</label>
        <el-input-number size="small" :model-value="numProp('maxLength', 500)" :min="0"
          @update:model-value="(v: any) => setProp('maxLength', v)" />
      </div>

      <template v-if="field.type === 'formula'">
        <div class="section-title">计算公式</div>
        <el-input size="small" :model-value="field.formula || ''" placeholder="例如 riskLevel == ''HIGH'' ? 3 : 1"
          @update:model-value="(v: any) => patch({ formula: String(v) })" />
        <div class="small muted mt8">仅可使用字段、数字、四则运算与比较逻辑，禁止函数调用</div>
      </template>

      <template v-if="field.type === 'paragraph'">
        <div class="section-title">说明文字</div>
        <el-input size="small" :model-value="strProp('content')" placeholder="展示给填报人的说明"
          @update:model-value="(v: any) => setProp('content', String(v))" />
      </template>

      <div class="section-title">智能识别</div>
      <div class="row">
        <span class="small">送 AI 检测</span>
        <el-switch :model-value="!!aiConfig.enabled" size="small"
          @update:model-value="(v: any) => setAi({ enabled: Boolean(v) })" />
        <span class="spacer" />
        <span class="small">敏感字段</span>
        <el-switch :model-value="!!aiConfig.sensitive" size="small"
          @update:model-value="(v: any) => setAi({ sensitive: Boolean(v) })" />
      </div>
      <el-input class="mt8" size="small" :model-value="String(aiConfig.semantic || '')" placeholder="语义类型，如 risk_description"
        @update:model-value="(v: any) => setAi({ semantic: String(v) })" />

      <el-divider />
      <RuleEditor :designer="designer" :path="path" />
    </template>
  </div>
</template>

<script setup lang="ts">
// 字段属性面板。左边画布点中哪个字段，这边就显示哪个字段的配置。
// 代码拆得比较碎，主要是怕以后加属性的时候找不到地方。
import { computed } from 'vue'
import type { FieldSchema } from '@/validation/engine'
import type { Designer } from '@/designer/useDesigner'
import { fieldDef } from '@/designer/fieldDefs'
import RuleEditor from './RuleEditor.vue'

const props = defineProps<{ designer: Designer; path: string }>()

// 当前选中的字段，没选中就是 undefined，模板里 v-if="!field" 会走空状态
const field = computed<FieldSchema | undefined>(() => props.designer.getField(props.path))

// 类型的中文名，找不到就按单行文本算，省得界面上显示个空白
function typeName(leiXing?: string) {
  let zhenShiLeiXing = 'input'
  if (leiXing) {
    zhenShiLeiXing = leiXing
  }
  const ziDuanDingYi = fieldDef(zhenShiLeiXing)
  return ziDuanDingYi.name
}

// 只有选择类的字段才显示“选项设置”，文本字段给它一堆选项也没用
const hasOptions = computed(() => {
  const xuanXiangLeiXing = ['radio', 'checkbox', 'select', 'cascader']
  let dangQianLeiXing = ''
  if (field.value && field.value.type) {
    dangQianLeiXing = field.value.type
  }
  return xuanXiangLeiXing.includes(dangQianLeiXing)
})

// 数值相关的字段才显示最小 / 最大 / 小数位
const isNumberLike = computed(() => {
  const shuZhiLeiXing = ['number', 'slider', 'rate']
  let dangQianLeiXing = ''
  if (field.value && field.value.type) {
    dangQianLeiXing = field.value.type
  }
  return shuZhiLeiXing.includes(dangQianLeiXing)
})

// 选项列表。老数据里可能没有 props，或者 options 根本不是数组，都得防一手
const options = computed(() => {
  let peiZhi: Record<string, any> | undefined = undefined
  if (field.value && field.value.props) {
    peiZhi = field.value.props
  }

  let yuanShiXuanXiang: any = undefined
  if (peiZhi) {
    yuanShiXuanXiang = peiZhi.options
  }

  if (Array.isArray(yuanShiXuanXiang)) {
    return yuanShiXuanXiang as { label: string; value: any }[]
  }
  return []
})

// AI 识别配置，没有就当空对象，模板里取 enabled / sensitive 不会报错
const aiConfig = computed<Record<string, any>>(() => {
  let peiZhi: Record<string, unknown> | undefined = undefined
  if (field.value && field.value.ai) {
    peiZhi = field.value.ai
  }
  if (peiZhi) {
    return peiZhi as Record<string, any>
  }
  return {}
})

// 改字段本身的属性，比如 label、key、required
function patch(xiuGai: Partial<FieldSchema>) {
  props.designer.updateField(props.path, xiuGai)
}

// 改 props 里的东西，比如 min、max、options
// 这里每次只传一个 key，简单是简单，就是多改几个属性得调好几次
function setProp(shuXingMing: string, zhi: any) {
  const xiuGai: Record<string, any> = {}
  xiuGai[shuXingMing] = zhi
  props.designer.updateProps(props.path, xiuGai)
}

// 取数字类型的属性，没有就给个默认值
// 注意 0 是合法值，不能用 || 判断，不然 0 会被当成空，这个坑我踩过
function numProp(shuXingMing: string, moRenZhi?: number) {
  let peiZhi: Record<string, any> | undefined = undefined
  if (field.value && field.value.props) {
    peiZhi = field.value.props
  }

  let yuanShiZhi: any = undefined
  if (peiZhi) {
    yuanShiZhi = peiZhi[shuXingMing]
  }

  if (yuanShiZhi == null) {
    return moRenZhi
  }
  return Number(yuanShiZhi)
}

// 取字符串属性，空值统一变空串
function strProp(shuXingMing: string) {
  let peiZhi: Record<string, any> | undefined = undefined
  if (field.value && field.value.props) {
    peiZhi = field.value.props
  }

  let yuanShiZhi: any = undefined
  if (peiZhi) {
    yuanShiZhi = peiZhi[shuXingMing]
  }

  if (yuanShiZhi === null || yuanShiZhi === undefined) {
    return ''
  }
  return String(yuanShiZhi)
}

// 改 AI 配置的时候要把原来的配置合进来，不能只传改的那一项
// 不然一开“敏感字段”，之前填的 semantic 就没了，别问为啥，问就是踩过
function setAi(gaiDong: Record<string, any>) {
  const jiuPeiZhi = aiConfig.value
  const xinPeiZhi: Record<string, any> = { ...jiuPeiZhi }

  const yaoGaiDeKey = Object.keys(gaiDong)
  for (let i = 0; i < yaoGaiDeKey.length; i++) {
    const yiGeKey = yaoGaiDeKey[i]
    xinPeiZhi[yiGeKey] = gaiDong[yiGeKey]
  }

  patch({ ai: xinPeiZhi })
}

// 加一个选项，编号按当前数量往后排
// 这里没查重，真重复了用户自己改一下就行，先这么写着
function addOption() {
  const jiuXuanXiang = options.value
  const xiaYiGeHao = jiuXuanXiang.length + 1
  const xinXuanXiang = {
    label: `选项${xiaYiGeHao}`,
    value: `OPT${xiaYiGeHao}`
  }
  const xinLieBiao = [...jiuXuanXiang, xinXuanXiang]
  setProp('options', xinLieBiao)
}

// 删除选项，用 for 循环拼一个新数组
// 用 filter 一行就完事了，但我老觉得下标对不上，还是循环看着清楚
function removeOption(xuHao: number) {
  const jiuXuanXiang = options.value
  const xinLieBiao: { label: string; value: any }[] = []
  for (let i = 0; i < jiuXuanXiang.length; i++) {
    if (i !== xuHao) {
      xinLieBiao.push(jiuXuanXiang[i])
    }
  }
  setProp('options', xinLieBiao)
}

// 改选项的文字或值，注意只改命中的那一条，其他的原样放回去
function updateOption(xuHao: number, key: 'label' | 'value', zhi: string) {
  const jiuXuanXiang = options.value
  const xinLieBiao: { label: string; value: any }[] = []
  for (let i = 0; i < jiuXuanXiang.length; i++) {
    if (i === xuHao) {
      const xinXuanXiang = { ...jiuXuanXiang[i] }
      if (key === 'label') {
        xinXuanXiang.label = zhi
      } else {
        xinXuanXiang.value = zhi
      }
      xinLieBiao.push(xinXuanXiang)
    } else {
      xinLieBiao.push(jiuXuanXiang[i])
    }
  }
  setProp('options', xinLieBiao)
}

// 一键套“是 / 否”，省得用户手打两遍
function applyYesNo() {
  const shiXuanXiang = { label: '是', value: 'YES' }
  const fouXuanXiang = { label: '否', value: 'NO' }
  setProp('options', [shiXuanXiang, fouXuanXiang])
}
</script>

<style scoped>
.property-panel { padding: 16px; }
.panel-head { display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 16px; }
.section-title { font-weight: 650; font-size: 13px; margin: 18px 0 8px; padding-left: 8px; border-left: 3px solid var(--brand); }
.form-grid { display: grid; grid-template-columns: 76px 1fr; gap: 8px; align-items: center; }
.form-grid label { font-size: 12px; color: var(--muted); }
.width-slider { flex: 1; max-width: 130px; }
</style>
