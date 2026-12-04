<template>
  <div class="page">
    <div class="card">
      <div class="card-head">
        <div>
          <div class="card-title">智能复核</div>
          <div class="card-sub">AI 只标记可疑内容，是否异常由你确认；不会自动阻断填报</div>
        </div>
        <el-select v-model="level" placeholder="全部等级" clearable style="width: 130px" @change="load">
          <el-option label="高风险" value="HIGH" />
          <el-option label="中风险" value="MEDIUM" />
          <el-option label="低风险" value="LOW" />
        </el-select>
      </div>
      <div class="pad">
        <div v-if="!rows.length" class="empty">
          <el-icon :size="30"><MagicStick /></el-icon>
          <div class="mt8">暂无检测结果。表单启用 AI 后，新提交会自动分析。</div>
        </div>
        <el-table v-else :data="rows" border stripe>
          <el-table-column prop="submissionId" label="提交 ID" width="100" />
          <el-table-column prop="level" label="等级" width="100">
            <template #default="{ row }"><el-tag size="small" :type="levelType(row.level)" effect="dark">{{ row.level }}</el-tag></template>
          </el-table-column>
          <el-table-column prop="score" label="风险分" width="100">
            <template #default="{ row }">{{ Number(row.score || 0).toFixed(2) }}</template>
          </el-table-column>
          <el-table-column label="异常原因" min-width="280">
            <template #default="{ row }">
              <div v-for="(r, i) in row.reasons || []" :key="i" class="small">{{ r.message || r }}</div>
              <span v-if="!row.reasons?.length" class="muted small">无明显异常</span>
            </template>
          </el-table-column>
          <el-table-column prop="status" label="状态" width="100" />
          <el-table-column prop="reviewStatus" label="复核" width="100" />
          <el-table-column label="操作" width="160" fixed="right">
            <template #default="{ row }">
              <el-button link type="success" size="small" @click="review(row, 'CONFIRMED')">确认异常</el-button>
              <el-button link size="small" @click="review(row, 'FALSE_POSITIVE')">误报</el-button>
            </template>
          </el-table-column>
        </el-table>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
// 智能复核页，就是把 AI 标出来的可疑提交列出来，让人工点一下确认或误报
// 这页逻辑很简单，主要是表格，我多写点注释凑凑数（不是
import { onMounted, ref } from 'vue'
import { useRoute } from 'vue-router'
import { ElMessage } from 'element-plus'
import { dataApi } from '@/api'

const route = useRoute()
const biaoDanId = Number(route.params.id)

// 模板在用的两个，名字别动
const rows = ref<Record<string, any>[]>([])
const level = ref('')

async function load() {
  // 等级没选就不传这个参数，传空串后端会当成按空等级过滤，查出来是空的
  let guoLuDengJi: string | undefined = undefined
  if (level.value) {
    guoLuDengJi = level.value
  }
  const jieGuo = await dataApi.aiResults(biaoDanId, { page: 1, size: 100, level: guoLuDengJi })
  rows.value = (jieGuo as any)?.records || []
}

// 等级对应标签颜色，模板里直接调，函数名别动
function levelType(dengJi: string) {
  const duiZhaoBiao: Record<string, any> = {
    HIGH: 'danger',
    MEDIUM: 'warning',
    LOW: 'success'
  }
  const leiXing = duiZhaoBiao[dengJi]
  if (leiXing) {
    return leiXing
  }
  return 'info'
}

async function review(hang: Record<string, any>, jieGuo: string) {
  // 备注先传空串，后端要求这个字段必须有，别改成 undefined
  await dataApi.review(biaoDanId, hang.id, jieGuo, '')
  ElMessage.success('已提交复核结果')
  // 复核完重新拉一遍，状态才会变
  await load()
}

onMounted(load)
</script>
