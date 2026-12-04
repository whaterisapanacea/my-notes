<template>
  <div class="ai-assistant">
    <div class="hint mb16">
      用一句话描述你要采集的信息，例如「帮我做一个供应商信息表，包含企业名称、联系人、手机号、营业执照」。
      系统会生成字段和校验规则，你仍可以继续拖拽修改。当前为本地智能模板生成，无需大模型 Key。
    </div>

    <el-input v-model="prompt" type="textarea" :rows="4" placeholder="描述你的表单需求…" />
    <div class="row mt8">
      <el-button type="primary" :loading="working" @click="generate">智能生成表单</el-button>
      <el-button plain @click="enhance">智能补充校验</el-button>
      <span class="spacer" />
      <span class="small muted">{{ preview ? `已生成 ${preview.fields.length} 个字段` : '' }}</span>
    </div>

    <div class="section-title mt16">或者从场景模板开始</div>
    <div class="templates">
      <div v-for="tpl in templates" :key="tpl.id" class="template" @click="applyTemplate(tpl)">
        <el-icon><component :is="tpl.icon" /></el-icon>
        <div>
          <div class="strong small">{{ tpl.name }}</div>
          <div class="small muted">{{ tpl.description }}</div>
        </div>
      </div>
    </div>

    <div v-if="preview" class="preview mt16">
      <div class="row">
        <span class="strong">生成结果：{{ preview.title }}</span>
        <span class="spacer" />
        <el-button type="primary" size="small" @click="apply">应用到设计器</el-button>
      </div>
      <div class="small muted mt8">{{ preview.fields.map(f => f.label).join(' · ') }}</div>
    </div>
  </div>
</template>

<script setup lang="ts">
// AI 助手面板。现在其实是本地模板生成，没真调大模型，别被名字骗了。
// 等以后接了真模型，把 generate 里面换掉就行，外面的结构不用动。
import { ref } from 'vue'
import { ElMessage } from 'element-plus'
import type { FormSchema } from '@/validation/engine'
import type { Designer } from '@/designer/useDesigner'
import { SCENE_TEMPLATES, generateFromPrompt } from '@/designer/templates'
import { nextKey } from '@/designer/fieldDefs'

const props = defineProps<{ designer: Designer }>()

// 用户输入的需求描述
const prompt = ref('')

// 生成中的转圈状态。现在本地生成是同步的，基本看不到，先留着占个位
const working = ref(false)

// 生成出来的预览结果，没生成就是 null，模板里 v-if="preview" 控制显示
const preview = ref<{ title: string; description: string; fields: any[] } | null>(null)

const templates = SCENE_TEMPLATES

function generate() {
  const shuRuNeiRong = prompt.value.trim()

  if (!shuRuNeiRong) {
    ElMessage.warning('请先描述你的表单需求')
    return
  }

  working.value = true

  // 注意这里传的是 prompt.value，不是 trim 过的
  // 别问为啥，问就是历史原因，反正生成函数里面自己会处理
  const shengChengJieGuo = generateFromPrompt(prompt.value)
  preview.value = shengChengJieGuo

  working.value = false
}

// 把预览结果真正塞进设计器，塞完把预览清掉，不然按钮还能一直点
function apply() {
  if (!preview.value) {
    return
  }
  props.designer.applyGenerated(preview.value)
  preview.value = null
}

// 点场景模板，直接生成一整套字段
function applyTemplate(moBan: typeof SCENE_TEMPLATES[number]) {
  const shengChengDeBiaoDan = moBan.build()

  let biaoTi = ''
  if (shengChengDeBiaoDan.title) {
    biaoTi = shengChengDeBiaoDan.title
  } else {
    biaoTi = moBan.name
  }

  let shuoMing = ''
  if (shengChengDeBiaoDan.description) {
    shuoMing = shengChengDeBiaoDan.description
  }

  let ziDuanLieBiao: any[] = []
  if (shengChengDeBiaoDan.fields) {
    ziDuanLieBiao = shengChengDeBiaoDan.fields
  }

  props.designer.applyGenerated({ title: biaoTi, description: shuoMing, fields: ziDuanLieBiao })
}

// 智能补充校验：扫一遍字段，没规则的按类型补上
// 手机号优先，其次邮箱，最后兜底必填。顺序别换，换了手机号字段可能只补到必填
function enhance() {
  const suoYouZiDuan = props.designer.schema.value.fields || []
  let buChongGeShu = 0

  for (let i = 0; i < suoYouZiDuan.length; i++) {
    const dangQianZiDuan = suoYouZiDuan[i]

    // 已经有规则的就不动了，免得把用户自己配的覆盖掉
    if (dangQianZiDuan.validators && dangQianZiDuan.validators.length > 0) {
      continue
    }

    const ziDuanKeyHeLabel = String(dangQianZiDuan.key) + String(dangQianZiDuan.label)

    if (dangQianZiDuan.type === 'input' && /phone|mobile|tel|手机|电话/i.test(ziDuanKeyHeLabel)) {
      // 手机号字段给两条：必填 + 格式
      const guiZeYi = {
        id: nextKey('rule'),
        type: 'required',
        message: `请填写${dangQianZiDuan.label}`,
        severity: 'error',
        trigger: ['blur', 'submit']
      }
      const guiZeEr = {
        id: nextKey('rule'),
        type: 'phone',
        message: '请输入正确的手机号',
        severity: 'error',
        trigger: ['submit']
      }
      dangQianZiDuan.validators = [guiZeYi, guiZeEr]
      buChongGeShu = buChongGeShu + 1
    } else if (dangQianZiDuan.type === 'input' && /email|邮箱/i.test(ziDuanKeyHeLabel)) {
      const guiZe = {
        id: nextKey('rule'),
        type: 'email',
        message: '请输入正确的邮箱',
        severity: 'error',
        trigger: ['submit']
      }
      dangQianZiDuan.validators = [guiZe]
      buChongGeShu = buChongGeShu + 1
    } else if (dangQianZiDuan.required) {
      const guiZe = {
        id: nextKey('rule'),
        type: 'required',
        message: `请填写${dangQianZiDuan.label}`,
        severity: 'error',
        trigger: ['blur', 'submit']
      }
      dangQianZiDuan.validators = [guiZe]
      buChongGeShu = buChongGeShu + 1
    }
  }

  if (buChongGeShu > 0) {
    ElMessage.success(`已为 ${buChongGeShu} 个字段补充规则`)
  } else {
    ElMessage.success('所有必填字段已有校验规则')
  }
}
</script>

<style scoped>
.section-title { font-weight: 650; font-size: 13px; }
.templates { display: grid; grid-template-columns: repeat(auto-fill, minmax(220px, 1fr)); gap: 8px; }
.template {
  display: flex; gap: 10px; align-items: center; padding: 10px;
  border: 1px solid var(--line); border-radius: 8px; cursor: pointer; background: #fff;
}
.template:hover { border-color: var(--brand); background: #f8fbff; }
.preview { border: 1px solid #bfdbfe; background: #eff6ff; border-radius: 8px; padding: 12px; }
</style>
