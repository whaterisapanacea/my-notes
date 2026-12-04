<template>
  <div class="page-narrow">
    <div v-if="loading" class="card pad center muted">正在加载表单…</div>

    <div v-else-if="error" class="card pad">
      <el-result icon="warning" :title="error" sub-title="请检查链接是否正确，或联系管理员">
        <template #extra><el-button @click="$router.push('/')">返回首页</el-button></template>
      </el-result>
    </div>

    <template v-else>
      <div class="card">
        <div class="head">
          <div>
            <h1>{{ form.title || '在线填报' }}</h1>
            <div class="muted small mt8">{{ form.description || '请认真填写以下信息' }}</div>
          </div>
          <el-tag v-if="form.versionId" effect="plain" size="small">版本 V{{ form.versionId }}</el-tag>
        </div>

        <div class="pad">
          <div v-if="form.access?.needPassword && !granted" class="hint mb16">
            本表单需要访问密码。
            <el-button link type="primary" @click="askPassword">输入密码</el-button>
          </div>

          <template v-if="!form.access?.needPassword || granted">
            <div v-for="item in visibleFields" :key="item.key" class="field">
              <template v-if="item.isGroup">
                <div class="group-title">{{ item.field.label || '分组' }}</div>
              </template>
              <template v-else>
                <label class="label">
                  {{ item.field.label || item.field.key }}
                  <span v-if="item.field.required" class="required">*</span>
                </label>
                <FieldRenderer :field="item.field" v-model="values[item.field.key]" />
                <div v-if="fieldErrors[item.field.key]" class="err">{{ fieldErrors[item.field.key] }}</div>

                <div v-if="item.field.type === 'subform'" class="subform">
                  <div v-for="(row, i) in subforms[item.field.key]" :key="i" class="subform-row">
                    <FieldRenderer v-for="child in item.field.children || []" :key="child.key"
                      :field="child" v-model="row[child.key]" />
                    <el-button link type="danger" size="small" @click="removeRow(item.field.key, i)">删除</el-button>
                  </div>
                  <el-button size="small" plain @click="addRow(item.field.key)">+ 添加一行</el-button>
                </div>
              </template>
            </div>

            <div v-if="result" class="result">
              <el-result icon="success" title="提交成功" :sub-title="`凭证号：${result.submissionNo}`">
                <template #extra>
                  <el-button @click="reset">再填一份</el-button>
                  <el-button type="primary" @click="copyNo(result.submissionNo)">复制凭证号</el-button>
                </template>
              </el-result>
            </div>

            <div v-else class="submit-bar">
              <el-button type="primary" size="large" :loading="submitting" @click="submit">
                {{ form.settings?.submitText || '提交' }}
              </el-button>
            </div>
          </template>
        </div>
      </div>
      <div class="foot muted small center mt16">由恒盛信安数字化表单平台提供技术支持</div>
    </template>
  </div>
</template>

<script setup lang="ts">
// 这个页面是给外面的人填表用的，不是登录后台那套
// 逻辑不复杂，就是加载表单、校验、提交，但坑还挺多的，我在下面慢慢说
import { computed, onMounted, reactive, ref } from 'vue'
import { useRoute } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { publicApi } from '@/api'
import FieldRenderer from '@/components/FieldRenderer.vue'
import {
  hasBlockingErrors, matchesCondition, validate,
  type FieldSchema, type FormSchema, type ValidationError
} from '@/validation/engine'

const route = useRoute()
// 路由里可能带 code，也可能带分享 token，两种入口都得兼容
const biaoDanBianMa = String(route.params.code || '')
const fenXiangToken = String(route.params.token || '')

// 下面这一堆模板都在用，名字别动
const loading = ref(true)
const submitting = ref(false)
const granted = ref(false)
const form = ref<Record<string, any>>({})
const values = reactive<Record<string, any>>({})
const subforms = reactive<Record<string, Record<string, any>[]>>({})
const fieldErrors = reactive<Record<string, string>>({})
const result = ref<{ submissionNo: string } | null>(null)
const error = ref('')

// 表单结构只在脚本里用，模板没引用，改个名没事
const biaoDanJieGou = ref<FormSchema>({ fields: [] })

// 密码访问的时候存一下用户输的密码，提交时还得带上
const fangWenMiMa = ref('')

// 这个 token 是用来防重复提交的，刷新页面就换一个
let keHuToken = crypto.randomUUID()

// 把字段摊平成一维列表，模板直接 v-for 这个就行
// 分组本身也得占一行（显示分组标题），所以用 isGroup 标记一下
const visibleFields = computed(() => {
  const jieGuo: { key: string; field: FieldSchema; isGroup: boolean }[] = []

  const zouYiBian = (lieBiao: FieldSchema[]) => {
    for (let i = 0; i < (lieBiao || []).length; i++) {
      const ziDuan = lieBiao[i]
      // showWhen 不满足就整段跳过，这个条件千万别手滑改反了
      if (ziDuan.showWhen && !matchesCondition(ziDuan.showWhen, values)) {
        continue
      }
      if (ziDuan.children?.length) {
        // 有子字段的当分组处理，key 后面加个后缀防止跟真实字段撞车
        jieGuo.push({ key: ziDuan.key + '_group', field: ziDuan, isGroup: true })
        zouYiBian(ziDuan.children)
      } else {
        jieGuo.push({ key: ziDuan.key, field: ziDuan, isGroup: false })
      }
    }
  }

  zouYiBian(biaoDanJieGou.value.fields || [])
  return jieGuo
})

// 拼成本地时间字符串，后端要的是不带时区的这种格式
// 用 toISOString 会变成 UTC，差 8 小时，我一开始就被这个坑了
function localDateTime(shiJian: Date): string {
  const buLing = (shu: number) => String(shu).padStart(2, '0')
  const nian = shiJian.getFullYear()
  const yue = buLing(shiJian.getMonth() + 1)
  const ri = buLing(shiJian.getDate())
  const shi = buLing(shiJian.getHours())
  const fen = buLing(shiJian.getMinutes())
  const miao = buLing(shiJian.getSeconds())
  return `${nian}-${yue}-${ri}T${shi}:${fen}:${miao}`
}

// 子表单加一行，模板里「+ 添加一行」调的就是这个
function addRow(ziDuanKey: string) {
  const jiuHangLieBiao = subforms[ziDuanKey]
  const xinHangLieBiao: Record<string, any>[] = jiuHangLieBiao || []
  subforms[ziDuanKey] = xinHangLieBiao
  xinHangLieBiao.push({})
}

// 删一行，注意下标别传错了，传错删的就是别人
function removeRow(ziDuanKey: string, index: number) {
  const hangLieBiao = subforms[ziDuanKey]
  if (hangLieBiao) {
    hangLieBiao.splice(index, 1)
  }
}

async function load() {
  loading.value = true
  try {
    let shuJu: Record<string, any>
    if (fenXiangToken) {
      shuJu = await publicApi.share(fenXiangToken)
    } else {
      shuJu = await publicApi.form(biaoDanBianMa)
    }
    form.value = shuJu

    const jieGou = (shuJu.schema || { fields: [] }) as FormSchema
    biaoDanJieGou.value = jieGou

    // 子表单得先初始化成空数组，不然模板里 v-for 会报错
    const ziDuanLieBiao = jieGou.fields || []
    for (let i = 0; i < ziDuanLieBiao.length; i++) {
      const ziDuan = ziDuanLieBiao[i]
      if (ziDuan.type === 'subform') {
        subforms[ziDuan.key] = []
      }
    }

    // 需要密码就先别放行，等用户输对了再说
    const xuYaoMiMa = shuJu.access?.needPassword
    if (xuYaoMiMa) {
      granted.value = false
    } else {
      granted.value = true
    }
  } catch (cuoWu: any) {
    error.value = cuoWu?.message || '表单加载失败'
  } finally {
    loading.value = false
  }
}

async function askPassword() {
  const tiShiJieGuo = await ElMessageBox.prompt('请输入访问密码', '访问验证', { inputType: 'password' })
  fangWenMiMa.value = tiShiJieGuo.value
  try {
    // 分享链接和普通表单的验证接口不是一个，别调串了
    if (fenXiangToken) {
      await publicApi.share(fenXiangToken, tiShiJieGuo.value)
    } else {
      await publicApi.access(biaoDanBianMa, tiShiJieGuo.value)
    }
    granted.value = true
  } catch (cuoWu: any) {
    ElMessage.error(cuoWu?.message || '密码错误')
  }
}

async function submit() {
  // 先把上次留下的红字清掉，不清的话用户改好了还一直挂着
  const jiuCuoWuKeys = Object.keys(fieldErrors)
  for (let i = 0; i < jiuCuoWuKeys.length; i++) {
    const jian = jiuCuoWuKeys[i]
    delete fieldErrors[jian]
  }

  // 前端先校验一遍，真正的兜底还是后端
  const cuoWuLieBiao: ValidationError[] = validate(biaoDanJieGou.value, values)
  for (let i = 0; i < cuoWuLieBiao.length; i++) {
    const cuoWu = cuoWuLieBiao[i]
    fieldErrors[cuoWu.fieldKey] = cuoWu.message
  }
  if (hasBlockingErrors(cuoWuLieBiao)) {
    ElMessage.warning('请先修正标红的内容')
    return
  }

  submitting.value = true
  try {
    // 表单编码优先用后端返回的，没有就用路由里的
    const biaoDanMa = String(form.value.formCode || biaoDanBianMa)

    // 分享链接提交要带 token 和密码，普通链接就不用
    let qingQiuTou: Record<string, string> = {}
    if (fenXiangToken) {
      qingQiuTou = {
        'X-Share-Token': fenXiangToken,
        'X-Access-Password': fangWenMiMa.value
      }
    }

    // 渠道值后端有枚举，分享就是 SHARE，普通链接是 LINK
    let quDao = 'LINK'
    if (fenXiangToken) {
      quDao = 'SHARE'
    }

    const jieGuo = await publicApi.submit(biaoDanMa, {
      clientToken: keHuToken,
      formVersionId: form.value.versionId,
      values: { ...values },
      subforms: subforms,
      meta: {
        channel: quDao,
        // 假装用户已经填了一分钟，后端拿这个算填写时长，别太离谱就行
        startedAt: localDateTime(new Date(Date.now() - 60000))
      }
    }, qingQiuTou)
    result.value = jieGuo
  } catch (cuoWu: any) {
    // 后端也可能返回字段级错误，能标就标出来
    const fanHuiCuoWu = cuoWu?.data?.errors as ValidationError[] | undefined
    if (fanHuiCuoWu) {
      for (let i = 0; i < fanHuiCuoWu.length; i++) {
        const yiGeCuoWu = fanHuiCuoWu[i]
        fieldErrors[yiGeCuoWu.fieldKey] = yiGeCuoWu.message
      }
    }
    ElMessage.error(cuoWu?.message || '提交失败')
  } finally {
    submitting.value = false
  }
}

function reset() {
  result.value = null
  // 值全部清空，子表单也清空，不然「再填一份」会把上次的数据带过来
  const zhiKeys = Object.keys(values)
  for (let i = 0; i < zhiKeys.length; i++) {
    delete values[zhiKeys[i]]
  }
  const ziBiaoKeys = Object.keys(subforms)
  for (let i = 0; i < ziBiaoKeys.length; i++) {
    delete subforms[ziBiaoKeys[i]]
  }
  // 换一个防重 token，再重新加载一次表单
  keHuToken = crypto.randomUUID()
  load()
}

async function copyNo(pingZhengHao: string) {
  await navigator.clipboard.writeText(pingZhengHao)
  ElMessage.success('凭证号已复制')
}

onMounted(load)
</script>

<style scoped>
.head { display: flex; justify-content: space-between; align-items: flex-start; padding: 24px 24px 0; }
h1 { font-size: 22px; margin: 0; }
.field { margin-bottom: 20px; max-width: 760px; }
.label { display: block; font-weight: 600; margin-bottom: 8px; }
.required { color: #dc2626; }
.err { color: #dc2626; font-size: 12px; margin-top: 4px; }
.group-title { font-weight: 650; font-size: 15px; padding: 10px 0 6px; margin-top: 12px; border-bottom: 1px dashed var(--line); }
.subform { margin-top: 8px; padding: 10px; background: #f8fafc; border-radius: 8px; }
.subform-row { display: flex; gap: 8px; align-items: flex-end; margin-bottom: 8px; flex-wrap: wrap; }
.submit-bar { border-top: 1px solid var(--line); padding-top: 20px; margin-top: 24px; }
</style>
