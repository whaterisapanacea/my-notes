<template>
  <div class="designer">
    <div class="toolbar">
      <el-button size="small" @click="$router.push('/forms')"><el-icon><ArrowLeft /></el-icon>返回</el-button>
      <div class="title">
        <span class="strong">{{ d.schema.value.title || '未命名表单' }}</span>
        <el-tag size="small" effect="plain">草稿 V{{ d.versionNo.value }}</el-tag>
      </div>
      <span class="spacer" />
      <el-button size="small" @click="aiVisible = true"><el-icon><MagicStick /></el-icon>智能助手</el-button>
      <el-button size="small" :loading="checking" @click="check"><el-icon><CircleCheck /></el-icon>发布前检查</el-button>
      <el-button size="small" type="primary" :loading="d.saving.value" @click="save"><el-icon><DocumentChecked /></el-icon>保存</el-button>
      <el-button size="small" type="success" @click="publishVisible = true"><el-icon><Promotion /></el-icon>发布</el-button>
    </div>

    <div class="body">
      <aside class="left">
        <ComponentPalette @add="(type) => d.addField(type)" />
      </aside>

      <main class="center" @dragover.prevent>
        <div class="canvas-head card">
          <el-input v-model="d.schema.value.title" class="title-input" placeholder="给表单起个名字" />
          <el-input v-model="d.schema.value.description" class="desc-input" placeholder="一句话说明，让填报人知道要填什么" />
        </div>

        <div v-if="d.issues.value.length" class="issues">
          <div class="row">
            <span class="strong">发布前检查发现 {{ d.issues.value.length }} 个问题</span>
            <el-button link size="small" @click="d.issues.value = []">收起</el-button>
          </div>
          <div v-for="(issue, i) in d.issues.value" :key="i" class="issue row">
            <el-icon color="#dc2626"><WarningFilled /></el-icon>
            <span>{{ issue.message }}</span>
            <span class="spacer" />
            <el-button v-if="issue.path === 'fields'" link type="primary" size="small" @click="quickAddField">添加字段</el-button>
            <el-button link size="small" @click="locate(issue.path)">定位</el-button>
          </div>
        </div>

        <div class="canvas card pad">
          <div class="canvas-tip hint mb16">
            从左侧拖入组件即可添加字段；拖动字段左侧的
            <el-icon><Rank /></el-icon> 图标可排序或跨分组移动。右侧可修改属性与校验规则。
          </div>
          <FieldList path="" :fields="d.schema.value.fields || []" :designer="d" />
          <div v-if="!(d.schema.value.fields || []).length" class="canvas-empty">
            <el-icon :size="30"><MagicStick /></el-icon>
            <div class="mt8">画布还是空的，点击左侧组件或让智能助手帮你生成</div>
            <el-button class="mt16" type="primary" plain @click="aiVisible = true">打开智能助手</el-button>
          </div>
        </div>
      </main>

      <aside class="right">
        <el-tabs v-model="tab" class="right-tabs">
          <el-tab-pane label="字段属性" name="props">
            <PropertyPanel :designer="d" :path="d.selected.value" />
          </el-tab-pane>
          <el-tab-pane label="智能助手" name="ai">
            <AiAssistant :designer="d" />
          </el-tab-pane>
        </el-tabs>
      </aside>
    </div>

    <el-dialog v-model="publishVisible" title="发布表单" width="480px">
      <div class="hint mb16">发布后会生成不可修改的版本快照，正在填报的用户不受影响。之后修改只影响新草稿。</div>
      <el-form label-position="top">
        <el-form-item label="填报方式">
          <el-select v-model="publish.accessMode">
            <el-option label="登录后填报" value="LOGIN" />
            <el-option label="任何人匿名填报" value="ANONYMOUS" />
            <el-option label="密码访问" value="PASSWORD" />
            <el-option label="分享链接" value="LINK" />
          </el-select>
        </el-form-item>
        <el-form-item v-if="publish.accessMode === 'PASSWORD'" label="访问密码">
          <el-input v-model="publish.password" type="password" show-password placeholder="设置访问密码" />
        </el-form-item>
        <el-form-item label="可提交总份数（0 不限）">
          <el-input-number v-model="publish.quota" :min="0" style="width:100%" />
        </el-form-item>
        <el-form-item label="AI 智能异常识别">
          <el-switch v-model="publish.aiEnabled" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="publishVisible = false">取消</el-button>
        <el-button type="success" :loading="publishing" @click="doPublish">确认发布</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
// 设计器这一页东西最多，左边组件库、中间画布、右边属性面板
// 我当时写的时候脑子都快转不过来了，所以下面注释写得比较碎，见谅
import { nextTick, onBeforeUnmount, onMounted, reactive, ref } from 'vue'
import { useRoute } from 'vue-router'
import { ElMessage } from 'element-plus'
import { useDesigner } from '@/designer/useDesigner'
import ComponentPalette from '@/components/ComponentPalette.vue'
import FieldList from '@/components/FieldList.vue'
import PropertyPanel from '@/components/PropertyPanel.vue'
import AiAssistant from '@/components/AiAssistant.vue'
import { formApi } from '@/api'

const route = useRoute()
// 路由里的 id 是字符串，得转成数字，不然接口那边对不上
const biaoDanId = Number(route.params.id)

// d 是设计器的核心对象，模板里到处都是 d.xxx，这个名字真不能动
const d = useDesigner(biaoDanId)

// 右边面板当前在哪个 tab：props 是字段属性，ai 是智能助手
const tab = ref('props')
const aiVisible = ref(false)
const checking = ref(false)
const publishVisible = ref(false)
const publishing = ref(false)
const publish = reactive({ accessMode: 'LOGIN', password: '', quota: 0, aiEnabled: true })

/**
 * 后端给的 path 长这样：fields / fields.abc / fields.abc.validators
 * 画布里用的是数字下标，比如 0 / 0.2，所以得翻译一下，不然定位不到
 * 这个函数是我照着报错信息一点点试出来的，别问我为啥不直接让后端返回下标
 */
function zhaoZiDuanLuJing(ziDuanLieBiao: any[], ziDuanKey: string, qianZhui = ''): string | null {
  for (let i = 0; i < (ziDuanLieBiao || []).length; i++) {
    const ziDuan = ziDuanLieBiao[i]
    let zheLi = ''
    if (qianZhui) {
      zheLi = qianZhui + '.' + i
    } else {
      zheLi = String(i)
    }
    // 找到了就直接返回，不用再往下钻
    if (ziDuan?.key === ziDuanKey) {
      return zheLi
    }
    // 没找到就去子字段里接着找，子表单就是靠这个递归进去的
    const xiaCeng = zhaoZiDuanLuJing(ziDuan?.children || [], ziDuanKey, zheLi)
    if (xiaCeng) {
      return xiaCeng
    }
  }
  return null
}

// 点「定位」的时候调用，把对应的字段选中并滚到可视区域
function locate(luJing: string) {
  let ziDuanKey = ''
  if (luJing.startsWith('fields.')) {
    const shengXia = luJing.slice(7)
    const buFen = shengXia.split('.')
    ziDuanKey = buFen[0]
  }
  let ziDuanLuJing: string | null = null
  if (ziDuanKey) {
    const ziDuanLieBiao = d.schema.value.fields || []
    ziDuanLuJing = zhaoZiDuanLuJing(ziDuanLieBiao, ziDuanKey)
  }
  if (ziDuanLuJing) {
    d.selected.value = ziDuanLuJing
    tab.value = 'props'
    // 等 DOM 更新完再滚，不然选中的节点还没渲染出来
    nextTick(() => {
      const jieDian = document.querySelector('.field-node.active')
      if (jieDian) {
        jieDian.scrollIntoView({ behavior: 'smooth', block: 'center' })
      }
    })
    return
  }
  // 走到这里说明是表单级的问题，比如「至少需要一个字段」
  // 那就把画布闪一下，再弹个提示告诉用户去哪加字段
  d.selected.value = ''
  tab.value = 'props'
  nextTick(() => {
    const huaBu = document.querySelector('.canvas')
    if (huaBu) {
      huaBu.scrollIntoView({ behavior: 'smooth', block: 'center' })
      huaBu.classList.add('locate-flash')
      window.setTimeout(() => {
        huaBu.classList.remove('locate-flash')
      }, 1600)
    }
  })
  ElMessage.info('这是表单级问题：请在左侧组件库添加字段，或点击问题右侧的「添加字段」')
}

// 检查结果里那个「添加字段」按钮，点一下先塞个 input 进去
async function quickAddField() {
  d.addField('input')
  ElMessage.success('已添加字段，请继续设置它的名称和属性')
  nextTick(() => {
    const jieDian = document.querySelector('.field-node.active')
    if (jieDian) {
      jieDian.scrollIntoView({ behavior: 'smooth', block: 'center' })
    }
  })
  // 加完得先保存再检查，不然「至少一个字段」这个错还挂在那儿
  const baoCunHaoLe = await d.save()
  if (baoCunHaoLe) {
    await check()
  }
}

async function save() {
  await d.save()
}

async function check() {
  checking.value = true
  try {
    await d.check()
  } finally {
    checking.value = false
  }
}

async function doPublish() {
  publishing.value = true
  try {
    // 密码没填就传 undefined，别传空字符串
    let miMa: string | undefined = undefined
    if (publish.password) {
      miMa = publish.password
    }
    await d.publish({
      accessMode: publish.accessMode,
      accessPassword: miMa,
      quota: publish.quota,
      aiEnabled: publish.aiEnabled
    })
    publishVisible.value = false
  } catch (cuoWu: any) {
    // 40010 是后端约定的「发布检查没过」，单独提示一下更友好
    if (cuoWu?.code === 40010) {
      ElMessage.warning('发布检查未通过，请先运行「发布前检查」并按提示修改')
    } else {
      ElMessage.error(cuoWu?.message || '发布失败')
    }
  } finally {
    publishing.value = false
  }
}

onMounted(() => {
  // 设计器是全屏的，把 body 的滚动条先关掉，不然会出现两条滚动条
  document.body.style.overflow = 'hidden'
  d.load().catch((cuoWu) => {
    ElMessage.error(cuoWu?.message || '表单加载失败')
  })
})

onBeforeUnmount(() => {
  // 离开页面记得把滚动条还回去，不然别的页面就滚不动了
  document.body.style.overflow = ''
})
</script>

<style scoped>
.designer { height: 100vh; display: flex; flex-direction: column; overflow: hidden; }
.toolbar {
  display: flex; align-items: center; gap: 8px;
  flex-wrap: wrap; row-gap: 6px;
  padding: 10px 16px; background: #fff; border-bottom: 1px solid var(--line);
}
.title { display: flex; align-items: center; gap: 8px; margin-left: 8px; }
.body { flex: 1; display: flex; min-height: 0; }
.left { width: 240px; flex: 0 0 240px; background: #fff; border-right: 1px solid var(--line); overflow: auto; }
.center { flex: 1; overflow: auto; padding: 16px; min-width: 0; }
.right { width: 340px; flex: 0 0 340px; background: #fff; border-left: 1px solid var(--line); overflow: auto; }
.canvas-head { padding: 14px 16px; margin-bottom: 14px; }
.title-input :deep(.el-input__inner) { font-size: 16px; font-weight: 650; border: 0; padding-left: 0; }
.desc-input :deep(.el-input__inner) { border: 0; padding-left: 0; color: var(--muted); }
.canvas { min-height: 400px; transition: box-shadow .2s; }
.canvas.locate-flash { box-shadow: 0 0 0 3px rgba(220, 38, 38, .35); }
.canvas-empty { text-align: center; color: var(--muted); padding: 40px; }
.issues { background: #fef2f2; border: 1px solid #fecaca; border-radius: 10px; padding: 12px; margin-bottom: 12px; }
.issue { font-size: 12px; color: #991b1b; margin-top: 6px; }
.right-tabs :deep(.el-tabs__header) { margin: 0; padding: 0 16px; }
.right-tabs :deep(.el-tabs__content) { max-height: calc(100vh - 100px); overflow: auto; }
@media (max-width: 1100px) {
  .left { width: 200px; flex-basis: 200px; }
  .right { width: 300px; flex-basis: 300px; }
}
@media (max-width: 900px) {
  .left { width: 150px; flex-basis: 150px; }
  .right { width: 300px; flex-basis: 300px; }
}
</style>
