<template>
  <div class="palette">
    <el-input v-model="keyword" placeholder="搜索组件" clearable size="small" class="search">
      <template #prefix><el-icon><Search /></el-icon></template>
    </el-input>
    <div v-for="group in groups" :key="group" class="group">
      <div class="group-title">{{ group }}</div>
      <div class="items">
        <div
          v-for="def in grouped[group]"
          :key="def.type"
          class="palette-item"
          draggable="true"
          @dragstart="onDragStart($event, def.type)"
          @click="$emit('add', def.type)"
          :title="`点击添加，或拖到右侧画布：${def.name}`"
        >
          <el-icon><component :is="def.icon" /></el-icon>
          <span>{{ def.name }}</span>
        </div>
      </div>
    </div>
    <div class="tip">点击即可添加，也可以拖到画布指定位置</div>
  </div>
</template>

<script setup lang="ts">
// 左侧组件面板。可以点，也可以拖，两种方式都得能用。
// 搜索这里一开始想接后端接口，后来想想就几十个组件，前端过滤算了。
import { computed, ref } from 'vue'
import { FIELD_DEFS, FIELD_GROUPS } from '@/designer/fieldDefs'

defineEmits<{ add: [type: string] }>()

// 搜索关键词，v-model 直接绑在输入框上
const keyword = ref('')

// 按分组把组件整理好，模板里直接 grouped[group] 取
// 没搜索词就全显示，有搜索词就名称和 type 都匹配一下，省得用户记不住英文
const grouped = computed(() => {
  const fenZuJieGuo: Record<string, typeof FIELD_DEFS> = {}

  for (let i = 0; i < FIELD_GROUPS.length; i++) {
    const dangQianFenZu = FIELD_GROUPS[i]
    const piPeiDeZuJian: typeof FIELD_DEFS = []

    for (let j = 0; j < FIELD_DEFS.length; j++) {
      const zuJianDingYi = FIELD_DEFS[j]

      if (zuJianDingYi.group !== dangQianFenZu) {
        continue
      }

      if (keyword.value) {
        const mingChengPiPei = zuJianDingYi.name.includes(keyword.value)
        const leiXingPiPei = zuJianDingYi.type.includes(keyword.value)
        if (!mingChengPiPei && !leiXingPiPei) {
          continue
        }
      }

      piPeiDeZuJian.push(zuJianDingYi)
    }

    fenZuJieGuo[dangQianFenZu] = piPeiDeZuJian
  }

  return fenZuJieGuo
})

const groups = FIELD_GROUPS

// 拖拽开始的时候把组件类型塞进 dataTransfer，右边画布靠这个认类型
// 注意 effectAllowed 要设成 copy，不然有些浏览器光标显示成禁止
function onDragStart(shiJian: DragEvent, leiXing: string) {
  if (!shiJian.dataTransfer) {
    return
  }
  shiJian.dataTransfer.setData('application/x-form-field', leiXing)
  shiJian.dataTransfer.effectAllowed = 'copy'
}
</script>

<style scoped>
.palette { padding: 12px; }
.search { margin-bottom: 12px; }
.group { margin-bottom: 14px; }
.group-title { font-size: 12px; color: var(--muted); font-weight: 600; margin-bottom: 8px; }
.items { display: grid; grid-template-columns: 1fr 1fr; gap: 6px; }
.palette-item {
  display: flex; align-items: center; gap: 6px;
  padding: 8px; border: 1px solid var(--line); border-radius: 8px;
  background: #fff; cursor: grab; font-size: 12px; user-select: none;
}
.palette-item:hover { border-color: var(--brand); color: var(--brand); background: #f8fbff; }
.palette-item:active { cursor: grabbing; }
.tip { font-size: 12px; color: var(--muted); line-height: 1.6; padding: 8px; background: #f9fafb; border-radius: 8px; }
</style>
