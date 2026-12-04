<template>
  <div class="field-render">
    <template v-if="field.type === 'input' || field.type === 'address'">
      <el-input :model-value="textValue" @update:model-value="emitValue" :placeholder="field.placeholder || '请输入'" :disabled="disabled" />
    </template>
    <template v-else-if="field.type === 'textarea'">
      <el-input :model-value="textValue" @update:model-value="emitValue" type="textarea"
        :rows="Number(field.props?.rows || 4)" :maxlength="Number(field.props?.maxLength || 500)"
        show-word-limit :placeholder="field.placeholder || '请输入'" :disabled="disabled" />
    </template>
    <template v-else-if="field.type === 'number'">
      <el-input-number :model-value="numberValue" @update:model-value="emitValue"
        :min="Number(field.props?.min ?? -Infinity)" :max="Number(field.props?.max ?? Infinity)"
        :precision="Number(field.props?.precision ?? 0)" :disabled="disabled" controls-position="right" />
    </template>
    <template v-else-if="field.type === 'radio'">
      <el-radio-group :model-value="textValue" @update:model-value="emitValue" :disabled="disabled">
        <el-radio v-for="opt in options" :key="String(opt.value)" :value="opt.value">{{ opt.label }}</el-radio>
      </el-radio-group>
    </template>
    <template v-else-if="field.type === 'checkbox'">
      <el-checkbox-group :model-value="arrayValue" @update:model-value="emitValue" :disabled="disabled">
        <el-checkbox v-for="opt in options" :key="String(opt.value)" :value="opt.value">{{ opt.label }}</el-checkbox>
      </el-checkbox-group>
    </template>
    <template v-else-if="field.type === 'select'">
      <el-select :model-value="textValue" @update:model-value="emitValue" clearable :disabled="disabled" placeholder="请选择">
        <el-option v-for="opt in options" :key="String(opt.value)" :label="opt.label" :value="opt.value" />
      </el-select>
    </template>
    <template v-else-if="field.type === 'date'">
      <el-date-picker :model-value="textValue" @update:model-value="emitValue" type="date"
        value-format="YYYY-MM-DD" placeholder="选择日期" :disabled="disabled" />
    </template>
    <template v-else-if="field.type === 'dateRange'">
      <el-date-picker :model-value="arrayValue" @update:model-value="emitValue" type="daterange"
        value-format="YYYY-MM-DD" start-placeholder="开始" end-placeholder="结束" :disabled="disabled" />
    </template>
    <template v-else-if="field.type === 'time'">
      <el-time-picker :model-value="textValue" @update:model-value="emitValue" value-format="HH:mm:ss"
        placeholder="选择时间" :disabled="disabled" />
    </template>
    <template v-else-if="field.type === 'switch'">
      <el-switch :model-value="Boolean(modelValue)" @update:model-value="emitValue" :disabled="disabled" />
    </template>
    <template v-else-if="field.type === 'rate'">
      <el-rate :model-value="numberValue" @update:model-value="emitValue" :max="Number(field.props?.max || 5)" :disabled="disabled" />
    </template>
    <template v-else-if="field.type === 'slider'">
      <el-slider :model-value="numberValue" @update:model-value="emitValue"
        :min="Number(field.props?.min ?? 0)" :max="Number(field.props?.max ?? 100)" :disabled="disabled" />
    </template>
    <template v-else-if="field.type === 'formula'">
      <el-input :model-value="textValue" disabled placeholder="根据公式自动计算" />
    </template>
    <template v-else-if="field.type === 'upload' || field.type === 'image'">
      <el-upload :disabled="disabled" :limit="Number(field.props?.maxCount || 3)"
        :accept="String(field.props?.accept || '')" list-type="picture-card">
        <el-icon><Plus /></el-icon>
      </el-upload>
      <div class="small muted mt8">支持 {{ String(field.props?.accept || '常见格式') }}，单个不超过 {{ field.props?.maxSizeMb || 10 }}MB</div>
    </template>
    <template v-else>
      <div class="placeholder">组件「{{ field.type }}」请在完整渲染器中配置</div>
    </template>
  </div>
</template>

<script setup lang="ts">
// 字段渲染器。只负责把值显示出来，用户改了以后把新值丢给外面。
// 这里千万别直接改 props，Vue 会报警告的，我刚学的时候就被骂过。
import { computed } from 'vue'
import type { FieldSchema } from '@/validation/engine'

const props = defineProps<{ field: FieldSchema; modelValue?: any; disabled?: boolean }>()
const emit = defineEmits<{ 'update:modelValue': [value: any] }>()

// 选项字段的配置。老数据可能没有 props.options，防一手
const options = computed(() => {
  let peiZhi: Record<string, any> | undefined = undefined
  if (props.field.props) {
    peiZhi = props.field.props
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

// 文本类控件统一拿字符串，null / undefined 显示成空
// 不然 el-input 里会冒出 "null" 四个字母，第一次见的时候我还以为是 bug
const textValue = computed(() => {
  if (props.modelValue === null || props.modelValue === undefined) {
    return ''
  }
  return String(props.modelValue)
})

// 数字控件要的是 number，转不出来就给 0，别给 NaN
// NaN 传给 el-input-number 会一直闪，别问我怎么知道的
const numberValue = computed(() => {
  const zhuanHuanHou = Number(props.modelValue)
  if (Number.isFinite(zhuanHuanHou)) {
    return zhuanHuanHou
  }
  return 0
})

// 多选、日期区间这种要数组，不是数组就给空数组
const arrayValue = computed(() => {
  if (Array.isArray(props.modelValue)) {
    return props.modelValue
  }
  return []
})

// 子组件只负责把新值丢出去，存哪儿是外面的事
function emitValue(xinZhi: any) {
  emit('update:modelValue', xinZhi)
}
</script>

<style scoped>
.field-render :deep(.el-select), .field-render :deep(.el-date-editor) { width: 100%; }
.placeholder { color: var(--muted); font-size: 12px; padding: 8px; background: #f9fafb; border-radius: 6px; }
</style>
