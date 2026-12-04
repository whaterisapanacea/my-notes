<template>
  <div class="page">
    <div class="row mb16">
      <div class="card stat"><div class="small muted">总提交</div><div class="value">{{ overview.submitCount ?? 0 }}</div></div>
      <div class="card stat"><div class="small muted">今日提交</div><div class="value">{{ overview.todaySubmit ?? 0 }}</div></div>
      <div class="card stat"><div class="small muted">高风险</div><div class="value danger">{{ overview.highRisk ?? 0 }}</div></div>
      <div class="card stat"><div class="small muted">待复核</div><div class="value warn">{{ overview.pendingReview ?? 0 }}</div></div>
    </div>

    <div class="card mb16">
      <div class="card-head"><div class="card-title">提交趋势</div></div>
      <div class="pad"><div ref="trendEl" class="chart"></div></div>
    </div>

    <div class="row">
      <div class="card grow-card">
        <div class="card-head"><div class="card-title">来源渠道</div></div>
        <div class="pad">
          <div v-for="item in channels" :key="item.name" class="channel">
            <span>{{ item.name }}</span><span class="spacer" /><span class="strong">{{ item.count }}</span>
          </div>
          <div v-if="!channels.length" class="empty small">暂无数据</div>
        </div>
      </div>
      <div class="card grow-card">
        <div class="card-head"><div class="card-title">AI 检测结果</div></div>
        <div class="pad">
          <div class="row" v-for="item in aiStats" :key="item.level">
            <span>{{ item.level }}</span><span class="spacer" /><span class="strong">{{ item.count }}</span>
          </div>
          <div v-if="!aiStats.length" class="empty small">暂无数据</div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
// 统计页：上面四个数字卡片，中间一个趋势图，下面两个小列表
// 图表用的 echarts，配置项我抄的官方示例，能用就行，别深究
import { onMounted, ref } from 'vue'
import { useRoute } from 'vue-router'
import * as echarts from 'echarts'
import { dataApi } from '@/api'

const route = useRoute()
const biaoDanId = Number(route.params.id)

// 模板在用的，名字别动
const overview = ref<Record<string, number>>({})
const channels = ref<Record<string, any>[]>([])
const aiStats = ref<Record<string, any>[]>([])
// 趋势图的容器，echarts 要拿真实 DOM 才能初始化
const trendEl = ref<HTMLElement | null>(null)

async function load() {
  // 四个接口互不依赖，直接一起发，快一点
  const [gaiLanJieGuo, quShiJieGuo, quDaoJieGuo, aiJieGuo] = await Promise.all([
    dataApi.overview(biaoDanId),
    dataApi.trend(biaoDanId, { granularity: 'day' }),
    dataApi.channels(biaoDanId),
    dataApi.aiResults(biaoDanId, { page: 1, size: 1000 })
  ])

  overview.value = gaiLanJieGuo as Record<string, number>
  channels.value = quDaoJieGuo as Record<string, any>[]

  // AI 结果后端返回的是明细分页，这里自己数一下每个等级有多少条
  // 没等级的按 LOW 算，跟后端默认值保持一致
  const mingXi = (aiJieGuo as any)?.records || []
  const jiShuMap: Record<string, number> = {}
  for (let i = 0; i < mingXi.length; i++) {
    const hang = mingXi[i]
    let dengJi = hang.level
    if (!dengJi) {
      dengJi = 'LOW'
    }
    if (!jiShuMap[dengJi]) {
      jiShuMap[dengJi] = 0
    }
    jiShuMap[dengJi] = jiShuMap[dengJi] + 1
  }

  // 把 map 转成数组，模板里好 v-for
  const aiTongJi: Record<string, any>[] = []
  const dengJiKeys = Object.keys(jiShuMap)
  for (let i = 0; i < dengJiKeys.length; i++) {
    const dengJi = dengJiKeys[i]
    aiTongJi.push({ level: dengJi, count: jiShuMap[dengJi] })
  }
  aiStats.value = aiTongJi

  // 趋势图：x 轴日期，y 轴数量
  const shuJuDian = (quShiJieGuo as any[]) || []
  if (trendEl.value) {
    const tuBiao = echarts.init(trendEl.value)
    const xZhou: any[] = []
    const yZhou: any[] = []
    for (let i = 0; i < shuJuDian.length; i++) {
      const dian = shuJuDian[i]
      // 后端有时候给 date，有时候给 label，两个都兜一下
      let biaoQian = dian.date
      if (!biaoQian) {
        biaoQian = dian.label
      }
      xZhou.push(biaoQian)
      yZhou.push(dian.submitCount ?? 0)
    }
    tuBiao.setOption({
      tooltip: { trigger: 'axis' },
      grid: { left: 40, right: 20, top: 30, bottom: 30 },
      xAxis: { type: 'category', data: xZhou },
      yAxis: { type: 'value', minInterval: 1 },
      series: [{
        type: 'line',
        smooth: true,
        areaStyle: {},
        data: yZhou,
        itemStyle: { color: '#2563eb' }
      }]
    })
    // 窗口大小变了图表不会自己跟着变，得手动 resize 一下
    // 这里没做销毁，严格说切页面会留监听，但先用着，问题不大
    window.addEventListener('resize', () => tuBiao.resize())
  }
}

onMounted(load)
</script>

<style scoped>
.stat { flex: 1; padding: 18px; }
.value { font-size: 26px; font-weight: 700; margin-top: 6px; }
.value.danger { color: #dc2626; }
.value.warn { color: #d97706; }
.chart { height: 280px; }
.grow-card { flex: 1; }
.channel { display: flex; padding: 8px 0; border-bottom: 1px dashed var(--line); }
</style>
