<template>
  <div class="page">
    <div class="card">
      <div class="card-head">
        <div>
          <div class="card-title">填报数据</div>
          <div class="card-sub">共 {{ total }} 条提交记录</div>
        </div>
        <div class="row">
          <el-input v-model="keyword" placeholder="搜索凭证号 / 填报人" clearable style="width: 220px" @keyup.enter="load" />
          <el-button type="primary" plain @click="load">查询</el-button>
          <el-button type="success" :loading="exporting" @click="exportData"><el-icon><Download /></el-icon>导出 Excel</el-button>
        </div>
      </div>

      <div class="pad">
        <el-table :data="rows" border stripe v-loading="loading" @row-click="openDetail">
          <el-table-column prop="submissionNo" label="凭证号" min-width="200" />
          <el-table-column prop="submitterName" label="填报人" width="120" />
          <el-table-column v-for="col in columns" :key="col.key" :label="col.label" min-width="140">
            <template #default="{ row }">{{ display(row.values?.[col.key]) }}</template>
          </el-table-column>
          <el-table-column prop="createTime" label="提交时间" min-width="170" />
          <el-table-column prop="aiLevel" label="AI 等级" width="100">
            <template #default="{ row }">
              <el-tag size="small" :type="levelType(row.aiLevel)" effect="plain">{{ row.aiLevel || '—' }}</el-tag>
            </template>
          </el-table-column>
          <el-table-column label="操作" width="150" fixed="right">
            <template #default="{ row }">
              <el-button link type="primary" size="small" @click.stop="openDetail(row)">详情</el-button>
              <el-button link type="danger" size="small" @click.stop="remove(row)">删除</el-button>
            </template>
          </el-table-column>
        </el-table>
        <div class="row mt16">
          <el-pagination background layout="prev, pager, next" :total="total" v-model:current-page="page" :page-size="20" @current-change="load" />
        </div>
      </div>
    </div>

    <el-drawer v-model="detailVisible" title="提交详情" size="520px">
      <div v-if="detail">
        <div class="row mb16">
          <span class="strong">{{ detail.submissionNo }}</span>
          <span class="spacer" />
          <el-tag size="small" effect="plain">{{ detail.status }}</el-tag>
        </div>
        <el-descriptions :column="1" border>
          <el-descriptions-item v-for="(value, key) in detail.values" :key="key" :label="labelOf(String(key))">
            {{ display(value) }}
          </el-descriptions-item>
        </el-descriptions>
        <div class="small muted mt16">提交时间：{{ detail.createTime }}</div>
      </div>
    </el-drawer>
  </div>
</template>

<script setup lang="ts">
// 这个页面是表单的数据列表，能查、能看详情、能删、能导出 Excel
// 表格列是从表单结构里动态取的，所以得先拿 schema 再算列
import { computed, onMounted, ref } from 'vue'
import { useRoute } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { dataApi, formApi } from '@/api'
import type { FieldSchema, FormSchema } from '@/validation/engine'

const route = useRoute()
// 路由参数是字符串，转成数字再给接口用
const biaoDanId = Number(route.params.id)

// 模板在用的变量，名字别乱动
const rows = ref<Record<string, any>[]>([])
const total = ref(0)
const page = ref(1)
const keyword = ref('')
const loading = ref(false)
const exporting = ref(false)
const detailVisible = ref(false)
const detail = ref<Record<string, any> | null>(null)

// 字段列表只在脚本里用，模板用的是 columns，所以这个可以改名
const ziDuanLieBiao = ref<FieldSchema[]>([])

// 动态列：只取有 key 的普通字段，子表单先不展示，最多取 8 列
// 取太多表格会挤成一坨，别问我怎么知道的
const columns = computed(() => {
  const jieGuo: { key: string; label: string }[] = []
  for (let i = 0; i < ziDuanLieBiao.value.length; i++) {
    const ziDuan = ziDuanLieBiao.value[i]
    if (!ziDuan.key) {
      continue
    }
    if (ziDuan.children) {
      continue
    }
    // 表头优先显示字段中文名，没配才退回 key，不然用户看到一串英文不知道是啥
    jieGuo.push({ key: String(ziDuan.key), label: ziDuan.label || String(ziDuan.key) })
    if (jieGuo.length >= 8) {
      break
    }
  }
  return jieGuo
})

async function load() {
  loading.value = true
  try {
    // 列表和表单结构一起请求，省得串行等两次
    let guanJianZi: string | undefined = undefined
    if (keyword.value) {
      guanJianZi = keyword.value
    }
    const [lieBiaoJieGuo, jieGouJieGuo] = await Promise.all([
      dataApi.query(biaoDanId, { page: page.value, size: 20, keyword: guanJianZi }),
      formApi.schema(biaoDanId)
    ])
    rows.value = lieBiaoJieGuo.records
    total.value = lieBiaoJieGuo.total

    const jieGou = jieGouJieGuo.schema as FormSchema | undefined
    if (jieGou && jieGou.fields) {
      ziDuanLieBiao.value = jieGou.fields
    } else {
      ziDuanLieBiao.value = []
    }
  } finally {
    loading.value = false
  }
}

// 表格里显示值，空的显示破折号，数组用顿号拼起来
function display(zhi: any) {
  if (zhi == null) {
    return '—'
  }
  if (Array.isArray(zhi)) {
    return zhi.join('、')
  }
  return String(zhi)
}

// 根据字段 key 找它的中文标题，找不到就显示 key 本身
function labelOf(ziDuanKey: string) {
  for (let i = 0; i < ziDuanLieBiao.value.length; i++) {
    const ziDuan = ziDuanLieBiao.value[i]
    if (ziDuan.key === ziDuanKey) {
      if (ziDuan.label) {
        return ziDuan.label
      }
      return ziDuanKey
    }
  }
  return ziDuanKey
}

// AI 等级对应标签颜色，没等级就灰色
function levelType(dengJi?: string) {
  const duiZhaoBiao: Record<string, any> = {
    HIGH: 'danger',
    MEDIUM: 'warning',
    LOW: 'success'
  }
  let chaZhaoKey = ''
  if (dengJi) {
    chaZhaoKey = dengJi
  }
  const leiXing = duiZhaoBiao[chaZhaoKey]
  if (leiXing) {
    return leiXing
  }
  return 'info'
}

async function openDetail(hang: Record<string, any>) {
  const xiangQing = await dataApi.detail(biaoDanId, hang.id)
  detail.value = xiangQing as Record<string, any>
  detailVisible.value = true
}

async function remove(hang: Record<string, any>) {
  // 删之前必须确认，这玩意儿删了可就找不回来了
  await ElMessageBox.confirm(`确定删除凭证号 ${hang.submissionNo} 吗？`, '提示', { type: 'warning' })
  await dataApi.remove(biaoDanId, hang.id)
  ElMessage.success('已删除')
  await load()
}

async function exportData() {
  exporting.value = true
  try {
    const wenJian = await dataApi.export(biaoDanId, {}) as unknown as Blob
    const diZhi = URL.createObjectURL(wenJian)
    // 搞个隐藏的 a 标签点一下，浏览器就会开始下载
    // 别问为啥不用 window.open，问就是那样会新开一个标签页，体验不好
    const lianJie = document.createElement('a')
    lianJie.href = diZhi
    lianJie.download = `form-${biaoDanId}.xlsx`
    lianJie.click()
    // 下载完把临时地址释放掉，不然内存会一直涨
    URL.revokeObjectURL(diZhi)
    ElMessage.success('导出完成')
  } catch (cuoWu: any) {
    ElMessage.error(cuoWu?.message || '导出失败')
  } finally {
    exporting.value = false
  }
}

onMounted(load)
</script>

<style scoped>
.el-table :deep(.el-table__row) { cursor: pointer; }
</style>
