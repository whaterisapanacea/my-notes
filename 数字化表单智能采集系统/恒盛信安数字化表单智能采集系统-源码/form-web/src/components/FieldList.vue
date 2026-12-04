<template>
  <div class="field-list" :data-path="path" @dragover.prevent @drop.stop="onDrop">
    <div
      v-for="(field, index) in fields"
      :key="field.id || field.key"
      class="field-node"
      :class="{ active: designer.selected.value === fieldPath(index) }"
      @click.stop="designer.selected.value = fieldPath(index)"
    >
      <div class="node-head">
        <el-icon class="handle"><Rank /></el-icon>
        <span class="node-label">{{ field.label || field.key }}</span>
        <span class="node-type">{{ typeName(field.type) }}</span>
        <span v-if="field.required" class="node-required">必填</span>
        <div class="node-actions">
          <el-button link size="small" title="上移" @click.stop="designer.moveField(fieldPath(index), -1)"><el-icon><ArrowUp /></el-icon></el-button>
          <el-button link size="small" title="下移" @click.stop="designer.moveField(fieldPath(index), 1)"><el-icon><ArrowDown /></el-icon></el-button>
          <el-button link size="small" title="复制" @click.stop="designer.duplicateField(fieldPath(index))"><el-icon><CopyDocument /></el-icon></el-button>
          <el-button link size="small" type="danger" title="删除" @click.stop="designer.removeField(fieldPath(index))"><el-icon><Delete /></el-icon></el-button>
        </div>
      </div>
      <div v-if="field.type === 'paragraph'" class="node-body muted small">{{ field.props?.content || '请填写以下信息' }}</div>
      <div v-if="field.type === 'divider'" class="node-body"><el-divider /></div>
      <FieldList
        v-if="field.children && field.children.length"
        :path="fieldPath(index)"
        :fields="field.children"
        :designer="designer"
      />
      <div v-else-if="field.children" class="node-body drop-hint small">把组件拖到这里，作为子字段</div>
    </div>
    <div v-if="!fields.length" class="drop-hint">把左侧组件拖到这里，或点击左侧组件添加</div>
  </div>
</template>

<script setup lang="ts">
// 字段列表，递归渲染每一层。拖拽排序用的是 sortablejs。
// 这块逻辑不算复杂，但拖拽的坐标计算我调了半天，别随便动。
import { onBeforeUnmount, onMounted, ref } from 'vue'
import Sortable from 'sortablejs'
import type { FieldSchema } from '@/validation/engine'
import type { Designer } from '@/designer/useDesigner'
import { fieldDef } from '@/designer/fieldDefs'

// 递归组件必须起名字，不然模板里 <FieldList> 认不出自己
defineOptions({ name: 'FieldList' })

const props = defineProps<{ path: string; fields: FieldSchema[]; designer: Designer }>()
const rongQiJieDian = ref<HTMLElement | null>(null)
let tuoZhuaiShiLi: Sortable | null = null

// 拼字段路径。根层就是 "0"、"1"，子层就是 "0.2" 这种
function fieldPath(xuHao: number) {
  if (props.path) {
    return props.path + '.' + xuHao
  }
  return String(xuHao)
}

// 类型的中文名，找不到就按单行文本算
function typeName(leiXing?: string) {
  let zhenShiLeiXing = 'input'
  if (leiXing) {
    zhenShiLeiXing = leiXing
  }
  return fieldDef(zhenShiLeiXing).name
}

onMounted(() => {
  if (!rongQiJieDian.value) {
    return
  }

  tuoZhuaiShiLi = Sortable.create(rongQiJieDian.value, {
    group: 'formFields',
    draggable: '.field-node',
    handle: '.handle',
    animation: 160,
    ghostClass: 'sort-ghost',
    onEnd(shiJian) {
      // from / to 上挂了 data-path，用来知道是从哪个容器拖到哪个容器
      let laiYuanLuJing = ''
      if (shiJian.from && shiJian.from.dataset && shiJian.from.dataset.path) {
        laiYuanLuJing = shiJian.from.dataset.path
      }

      let quXiangLuJing = ''
      if (shiJian.to && shiJian.to.dataset && shiJian.to.dataset.path) {
        quXiangLuJing = shiJian.to.dataset.path
      }

      // 这两个下标偶尔会是 null，得兜一下，不然后面算位置会变成 NaN
      let jiuWeiZhi = 0
      if (shiJian.oldIndex !== undefined && shiJian.oldIndex !== null) {
        jiuWeiZhi = shiJian.oldIndex
      }

      let xinWeiZhi = 0
      if (shiJian.newIndex !== undefined && shiJian.newIndex !== null) {
        xinWeiZhi = shiJian.newIndex
      }

      props.designer.applyDrag(laiYuanLuJing, quXiangLuJing, jiuWeiZhi, xinWeiZhi)
    }
  })
})

onBeforeUnmount(() => {
  if (tuoZhuaiShiLi) {
    tuoZhuaiShiLi.destroy()
  }
})

// 从左侧组件面板拖过来的情况，这里要算一下插到第几个位置
function onDrop(shiJian: DragEvent) {
  const chuanDiDuiXiang = shiJian.dataTransfer
  if (!chuanDiDuiXiang) {
    return
  }

  const tuoZhuaiLeiXing = chuanDiDuiXiang.getData('application/x-form-field')
  if (!tuoZhuaiLeiXing) {
    return
  }

  if (!shiJian.currentTarget) {
    return
  }

  const rongQi = shiJian.currentTarget as HTMLElement
  const suoYouJieDian = rongQi.querySelectorAll(':scope > .field-node')
  const jieDianLieBiao: HTMLElement[] = []
  for (let i = 0; i < suoYouJieDian.length; i++) {
    jieDianLieBiao.push(suoYouJieDian[i] as HTMLElement)
  }

  // 默认插到最后，然后从上往下找，鼠标在哪个节点上半部分就插到它前面
  let chaRuWeiZhi = jieDianLieBiao.length
  for (let i = 0; i < jieDianLieBiao.length; i++) {
    const weiZhi = jieDianLieBiao[i].getBoundingClientRect()
    const zhongXinY = weiZhi.top + weiZhi.height / 2
    if (shiJian.clientY < zhongXinY) {
      chaRuWeiZhi = i
      break
    }
  }

  props.designer.addField(tuoZhuaiLeiXing, props.path, chaRuWeiZhi)
}
</script>

<style scoped>
.field-list { min-height: 64px; }
.field-node {
  border: 1px solid var(--line);
  border-radius: 8px;
  background: #fff;
  margin-bottom: 8px;
  padding: 8px 10px;
  cursor: pointer;
  transition: border-color .15s, box-shadow .15s;
}
.field-node:hover { border-color: #bfdbfe; }
.field-node.active { border-color: var(--brand); box-shadow: 0 0 0 2px rgba(37, 99, 235, .12); }
.node-head { display: flex; align-items: center; gap: 8px; }
.handle { cursor: grab; color: #9ca3af; }
.node-label { font-weight: 600; }
.node-type, .node-required { font-size: 11px; color: var(--muted); background: #f3f4f6; padding: 1px 6px; border-radius: 4px; }
.node-required { color: #b91c1c; background: #fef2f2; }
.node-actions { margin-left: auto; display: flex; gap: 2px; }
.node-body { padding: 6px 8px 2px 24px; }
.drop-hint { border: 1px dashed #cbd5e1; border-radius: 8px; padding: 14px; text-align: center; color: #94a3b8; font-size: 12px; background: #fafcff; }
.sort-ghost { opacity: .4; background: #dbeafe; }
</style>
