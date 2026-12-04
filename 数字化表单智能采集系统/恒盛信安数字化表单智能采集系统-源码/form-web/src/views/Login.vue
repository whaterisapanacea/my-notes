<template>
  <div class="login">
    <div class="panel">
      <div class="brand">
        <div>
          <h1>恒盛信安 · 数字化表单</h1>
          <p>拖拽设计 · 智能校验 · 一键发布</p>
        </div>
      </div>

      <h2>欢迎回来</h2>
      <p class="muted small mb16">登录后即可开始设计和管理你的表单</p>

      <el-form label-position="top" @keyup.enter="submit">
        <el-form-item label="账号">
          <el-input v-model="username" size="large" placeholder="请输入账号" />
        </el-form-item>
        <el-form-item label="密码">
          <el-input v-model="password" type="password" size="large" show-password placeholder="请输入密码" />
        </el-form-item>
        <el-button type="primary" size="large" class="submit" :loading="loading" @click="submit">登录</el-button>
      </el-form>

      <div class="quick">
        <span class="small muted">演示账号一键填入：</span>
        <el-tag v-for="item in accounts" :key="item.u" size="small" class="pointer" effect="plain"
          @click="fill(item.u, item.p)">{{ item.u }}</el-tag>
      </div>
    </div>
    <div class="footer">让信息采集更简单、更智能</div>
  </div>
</template>

<script setup lang="ts">
// 登录页，没啥好说的，就是账号密码 + 几个演示账号的快捷标签
// 演示账号是给验收的人用的，别在生产环境留，我提醒一下自己
import { ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { useUserStore } from '@/stores/user'

// 模板在用的，名字别动
const username = ref('admin')
const password = ref('admin123')
const loading = ref(false)

// 下面这几个模板没直接引用，可以随便叫
const yongHuStore = useUserStore()
const luYouQi = useRouter()
const luYou = useRoute()

const accounts = [
  { u: 'admin', p: 'admin123' },
  { u: 'formadmin', p: 'form123' },
  { u: 'auditor', p: 'audit123' },
  { u: 'reporter', p: 'user123' }
]

// 点演示账号的标签，自动把账号密码填进去
// 注意这里的 u / p 是 accounts 里的字段名，不能改，模板要用
function fill(zhangHao: string, miMa: string) {
  username.value = zhangHao
  password.value = miMa
}

async function submit() {
  // 空值先挡一下，省得发个没用的请求
  if (!username.value || !password.value) {
    ElMessage.warning('请输入账号和密码')
    return
  }
  loading.value = true
  try {
    await yongHuStore.login(username.value, password.value)
    // 登录前想去的页面存在 redirect 里，没有就回表单列表
    let tiaoZhuan = '/forms'
    const chongDingXiang = luYou.query.redirect as string
    if (chongDingXiang) {
      tiaoZhuan = chongDingXiang
    }
    luYouQi.push(tiaoZhuan)
  } catch (cuoWu: any) {
    ElMessage.error(cuoWu?.message || '登录失败，请检查账号密码')
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.login {
  min-height: 100%;
  display: flex; flex-direction: column;
  align-items: center; justify-content: center;
  background: linear-gradient(135deg, #0f2f57 0%, #1f6fb2 100%);
  padding: 24px;
}
.panel {
  width: 420px; max-width: 100%;
  background: #fff; border-radius: 16px;
  padding: 32px; box-shadow: 0 20px 60px rgba(0,0,0,.18);
}
.brand { display: flex; gap: 12px; align-items: center; margin-bottom: 28px; }
.brand h1 { font-size: 17px; margin: 0; }
.brand p { font-size: 12px; color: var(--muted); margin: 2px 0 0; }
h2 { font-size: 22px; margin: 0 0 4px; }
.submit { width: 100%; }
.quick { margin-top: 20px; display: flex; gap: 6px; flex-wrap: wrap; align-items: center; }
.pointer { cursor: pointer; }
.footer { color: rgba(255,255,255,.65); font-size: 12px; margin-top: 24px; }
</style>
