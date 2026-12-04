import { createApp } from 'vue'
import { createPinia } from 'pinia'
import ElementPlus from 'element-plus'
import zhCn from 'element-plus/es/locale/lang/zh-cn'
import 'element-plus/dist/index.css'
import * as ElementPlusIconsVue from '@element-plus/icons-vue'
import App from './App.vue'
import { router } from './router'
import './styles/main.css'

// 整个应用就从这儿起步，别的地方都挂在它下面
const yingYong = createApp(App)

// 状态管理和路由得先装，页面上才能用
yingYong.use(createPinia())
yingYong.use(router)

// Element Plus 用中文包，不然日期选择器那些全是英文
yingYong.use(ElementPlus, { locale: zhCn })

// 图标一个个注册进去，用的时候直接 <el-icon><Edit /></el-icon> 就行
// 以前我一个一个手动 import，写烦了，干脆遍历一遍全注册
for (const [mingZi, zuJian] of Object.entries(ElementPlusIconsVue)) {
  yingYong.component(mingZi, zuJian)
}

// 最后挂到 index.html 里那个 #app 上
yingYong.mount('#app')
