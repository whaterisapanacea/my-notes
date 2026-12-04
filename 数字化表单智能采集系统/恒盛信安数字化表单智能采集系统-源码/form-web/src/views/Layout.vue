<template>
  <el-container class="layout">
    <el-aside width="216px" class="aside">
      <div class="brand">
        <div class="strong small">恒盛信安<br /><span class="muted">数字化表单平台</span></div>
      </div>
      <el-menu :default-active="route.path" router class="menu">
        <el-menu-item index="/forms"><el-icon><Document /></el-icon>我的表单</el-menu-item>
        <el-menu-item index="/forms-data" disabled><el-icon><DataAnalysis /></el-icon>数据查询</el-menu-item>
        <el-menu-item index="/audit" disabled><el-icon><Lock /></el-icon>审计日志</el-menu-item>
      </el-menu>
      <div class="aside-tip">
        <div class="strong small">小提示</div>
        <div class="small muted">在表单卡片上点击「设计」即可用拖拽方式搭建表单</div>
      </div>
    </el-aside>

    <el-container>
      <el-header class="header">
        <div class="strong">{{ (route.meta.title as string) || '我的表单' }}</div>
        <div class="row">
          <el-tag size="small" effect="plain">{{ user.roles.join('、') || '普通用户' }}</el-tag>
          <el-dropdown @command="onCommand">
            <span class="user pointer">{{ user.displayName }} <el-icon><ArrowDown /></el-icon></span>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item command="logout">退出登录</el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </div>
      </el-header>
      <el-main class="main"><router-view /></el-main>
    </el-container>
  </el-container>
</template>

<script setup lang="ts">
// 这个是后台的整体框架，左边菜单、右边内容，所有页面都套在里面
// 模板里 route 和 user 都在用，这俩名字千万别改
import { useRoute, useRouter } from 'vue-router'
import { ElMessageBox } from 'element-plus'
import { useUserStore } from '@/stores/user'

const route = useRoute()
// 模板没直接引用 router，不过还是按老习惯叫这个名字吧
const router = useRouter()
const user = useUserStore()

// 右上角用户下拉菜单，目前只有「退出登录」一项
async function onCommand(mingLing: string) {
  if (mingLing === 'logout') {
    // 退出前问一句，手滑点到就尴尬了
    await ElMessageBox.confirm('确定退出登录吗？', '提示', { type: 'warning' })
    user.logout()
    router.push('/login')
  }
}
</script>

<style scoped>
.layout { height: 100%; }
.aside { background: #0f2a44; display: flex; flex-direction: column; }
.brand { display: flex; gap: 10px; align-items: center; padding: 18px 16px; color: #fff; }
.brand .muted { color: #8fa8bd; }
.menu { border-right: 0; background: transparent; flex: 1; }
.menu :deep(.el-menu-item) { color: #c6d6e5; }
.menu :deep(.el-menu-item.is-active) { background: rgba(47,127,224,.18); color: #fff; }
.aside-tip { margin: 12px; padding: 12px; background: rgba(255,255,255,.06); border-radius: 10px; color: #c6d6e5; line-height: 1.6; }
.header {
  display: flex; align-items: center; justify-content: space-between;
  background: #fff; border-bottom: 1px solid var(--line); height: 60px;
}
.user { display: inline-flex; align-items: center; gap: 4px; }
.main { background: var(--bg); padding: 0; overflow: auto; }
</style>
