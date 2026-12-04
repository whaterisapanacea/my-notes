<template>
  <div class="page">
    <div class="card">
      <div class="card-head">
        <div>
          <div class="card-title">我的表单</div>
          <div class="card-sub">共 {{ total }} 张表单 · 点击卡片进入设计或查看数据</div>
        </div>
        <div class="row">
          <el-input v-model="keyword" placeholder="搜索表单名称或编码" clearable style="width: 220px" @keyup.enter="load" />
          <el-select v-model="status" placeholder="全部状态" clearable style="width: 130px" @change="load">
            <el-option label="草稿" value="DRAFT" />
            <el-option label="已发布" value="PUBLISHED" />
            <el-option label="已暂停" value="PAUSED" />
            <el-option label="已归档" value="ARCHIVED" />
          </el-select>
          <el-button type="primary" @click="createVisible = true"><el-icon><Plus /></el-icon>新建表单</el-button>
        </div>
      </div>

      <div class="pad">
        <div v-if="!list.length" class="empty">
          <el-icon :size="32"><Document /></el-icon>
          <div class="mt8">还没有表单，点击右上角「新建表单」开始</div>
        </div>
        <div class="grid">
          <div v-for="form in list" :key="form.id" class="form-card">
            <div class="row">
              <div class="icon"><el-icon><Document /></el-icon></div>
              <div class="grow">
                <div class="strong">{{ form.name }}</div>
                <div class="small muted">{{ form.code }}</div>
              </div>
              <el-tag size="small" :type="statusType(form.status)" effect="plain">{{ statusText(form.status) }}</el-tag>
            </div>
            <div class="desc">{{ form.description || '暂无描述' }}</div>
            <div class="meta">
              <span>提交 {{ form.submissionCount || 0 }} 份</span>
              <span>{{ accessText(form.accessMode) }}</span>
              <span v-if="form.aiEnabled" class="chip green">AI 开启</span>
            </div>
            <div class="actions">
              <el-button type="primary" size="small" @click="go('designer', form.id)">设计</el-button>
              <el-button size="small" @click="go('data', form.id)">数据</el-button>
              <el-button size="small" @click="go('stats', form.id)">统计</el-button>
              <el-button v-if="form.aiEnabled" size="small" @click="go('ai', form.id)">复核</el-button>
              <el-dropdown @command="(cmd: string) => onCommand(cmd, form)">
                <el-button size="small"><el-icon><MoreFilled /></el-icon></el-button>
                <template #dropdown>
                  <el-dropdown-menu>
                    <el-dropdown-item command="publish">发布 / 更新</el-dropdown-item>
                    <el-dropdown-item v-if="form.status === 'PUBLISHED'" command="pause">暂停填报</el-dropdown-item>
                    <el-dropdown-item v-if="form.status === 'PAUSED'" command="resume">恢复填报</el-dropdown-item>
                    <el-dropdown-item command="duplicate">复制表单</el-dropdown-item>
                    <el-dropdown-item command="link">分享链接</el-dropdown-item>
                    <el-dropdown-item command="delete" divided>删除表单</el-dropdown-item>
                  </el-dropdown-menu>
                </template>
              </el-dropdown>
            </div>
          </div>
        </div>
        <div class="row mt16" v-if="total > size">
          <el-pagination background layout="prev, pager, next" :total="total" v-model:current-page="page" :page-size="size" @current-change="load" />
        </div>
      </div>
    </div>

    <el-dialog v-model="createVisible" title="新建表单" width="520px">
      <el-form label-position="top">
        <el-form-item label="表单名称">
          <el-input v-model="newForm.name" placeholder="例如：信息安全自查表" />
        </el-form-item>
        <el-form-item label="表单编码（英文，提交后不变）">
          <el-input v-model="newForm.code" placeholder="留空自动生成" />
        </el-form-item>
        <el-form-item label="说明">
          <el-input v-model="newForm.description" type="textarea" :rows="2" placeholder="给填报人的一句话说明" />
        </el-form-item>
        <el-form-item label="从模板开始（可留空）">
          <el-select v-model="newForm.template" placeholder="空白表单" clearable>
            <el-option v-for="t in templates" :key="t.id" :label="t.name" :value="t.id" />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="createVisible = false">取消</el-button>
        <el-button type="primary" :loading="creating" @click="create">创建并开始设计</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="linkVisible" title="分享链接" width="560px">
      <div class="small muted mb16">链接只显示一次，请复制后妥善保存。可设置有效期和最大使用次数。</div>
      <el-form label-position="top">
        <el-form-item label="链接名称"><el-input v-model="link.name" placeholder="例如：供应商填报链接" /></el-form-item>
        <el-row :gutter="12">
          <el-col :span="12"><el-form-item label="最大使用次数（0 不限）"><el-input-number v-model="link.maxUses" :min="0" style="width:100%" /></el-form-item></el-col>
          <el-col :span="12"><el-form-item label="访问密码（可选）"><el-input v-model="link.password" placeholder="留空无需密码" /></el-form-item></el-col>
        </el-row>
      </el-form>
      <div v-if="createdLink" class="hint">
        <div class="strong mb8">链接已创建</div>
        <el-input :model-value="createdLink.url" readonly />
        <div class="small muted mt8">token：{{ createdLink.token }}</div>
      </div>
      <template #footer>
        <el-button @click="linkVisible = false">关闭</el-button>
        <el-button type="primary" @click="createLink">生成链接</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
// 这个页面就是「我的表单」列表页，说白了就是一屏卡片
// 我当时写的时候图省事，好多逻辑都塞一个函数里了，现在拆开一点，看着顺眼些
import { onMounted, reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { formApi } from '@/api'
import { SCENE_TEMPLATES } from '@/designer/templates'

// 路由对象，模板里没直接用，我就按自己习惯叫 router 了
const router = useRouter()

// 下面这几个模板都在用，名字千万别动，动了页面直接白屏
const list = ref<Record<string, any>[]>([])
const total = ref(0)
const page = ref(1)
const size = 12

// 搜索条件：一个关键字，一个状态下拉
const keyword = ref('')
const status = ref('')

// 新建表单的弹窗开关
const createVisible = ref(false)
const creating = ref(false)

// 分享链接弹窗，跟新建那个是两码事，别搞混了
const linkVisible = ref(false)

// 当前点开的是哪张表单。这个只在脚本里用，模板没引用，改个名问题不大
const dangQianBiaoDan = ref<Record<string, any>>({})
const createdLink = ref<Record<string, any> | null>(null)

// 模板列表是前端写死的常量，不走接口，别问为啥，问就是历史原因
const templates = SCENE_TEMPLATES

const newForm = reactive({ name: '', code: '', description: '', template: '' })
const link = reactive({ name: '填报链接', maxUses: 0, password: '' })

// 拉列表。空字符串得转成 undefined，不然后端会当成真的按空串去搜
async function load() {
  let guanJianZi: string | undefined = undefined
  if (keyword.value) {
    guanJianZi = keyword.value
  }
  let zhuangTai: string | undefined = undefined
  if (status.value) {
    zhuangTai = status.value
  }
  const jieGuo = await formApi.list({
    page: page.value,
    size: size,
    keyword: guanJianZi,
    status: zhuangTai
  })
  list.value = jieGuo.records
  total.value = jieGuo.total
}

// 状态转中文。模板里直接调这个函数，函数名不能改
function statusText(zhuangTai: string) {
  const duiZhaoBiao: Record<string, string> = {
    DRAFT: '草稿',
    PUBLISHED: '已发布',
    PAUSED: '已暂停',
    ARCHIVED: '已归档'
  }
  const wenAn = duiZhaoBiao[zhuangTai]
  if (wenAn) {
    return wenAn
  }
  // 没对上就原样返回，正常不会走到这里
  return zhuangTai
}

// 标签颜色也单独抽一个函数，省得模板里写一长串三元
function statusType(zhuangTai: string) {
  const duiZhaoBiao: Record<string, any> = {
    PUBLISHED: 'success',
    PAUSED: 'warning',
    DRAFT: 'info',
    ARCHIVED: 'info'
  }
  const leiXing = duiZhaoBiao[zhuangTai]
  if (leiXing) {
    return leiXing
  }
  return 'info'
}

// 填报方式的中文说明，同样模板在调，名字别动
function accessText(fangShi: string) {
  const duiZhaoBiao: Record<string, string> = {
    LOGIN: '登录后填报',
    ANONYMOUS: '匿名填报',
    PASSWORD: '密码访问',
    LINK: '链接访问',
    WHITELIST: '白名单'
  }
  const wenAn = duiZhaoBiao[fangShi]
  if (wenAn) {
    return wenAn
  }
  return fangShi
}

// 跳设计器 / 数据页 / 统计页都走这里
function go(luYouMing: string, biaoDanId: number) {
  router.push({ name: luYouMing, params: { id: biaoDanId } })
}

async function create() {
  // 名称是必填的，先拦一下，不然后面接口报错更难懂
  if (!newForm.name.trim()) {
    ElMessage.warning('请填写表单名称')
    return
  }
  creating.value = true
  try {
    // 编码留空就自己造一个，取时间戳后 8 位，凑合能用
    let bianMa = newForm.code.trim()
    if (!bianMa) {
      const shiJianChuo = Date.now().toString()
      bianMa = 'FORM_' + shiJianChuo.slice(-8)
    }
    const biaoDan = await formApi.create({
      name: newForm.name,
      code: bianMa,
      description: newForm.description
    })
    // 选了模板就得把模板结构写进去，这一步我一开始漏了，结果建出来是空表单
    if (newForm.template) {
      let muBan: (typeof templates)[number] | null = null
      for (let i = 0; i < templates.length; i++) {
        if (templates[i].id === newForm.template) {
          muBan = templates[i]
          break
        }
      }
      if (muBan) {
        const jieGou = muBan.build()
        // 保存前必须先拿 revision，不然会提示版本冲突，这个坑我踩过
        const jiuJieGou = await formApi.schema(biaoDan.id)
        await formApi.saveSchema(biaoDan.id, {
          revision: jiuJieGou.revision,
          schema: { ...jieGou, formId: biaoDan.id, formCode: bianMa, title: biaoDan.name },
          changeLog: '从模板创建'
        })
      }
    }
    ElMessage.success('创建成功，已进入设计器')
    createVisible.value = false
    Object.assign(newForm, { name: '', code: '', description: '', template: '' })
    await load()
    go('designer', biaoDan.id)
  } catch (cuoWu: any) {
    ElMessage.error(cuoWu?.message || '创建失败')
  } finally {
    creating.value = false
  }
}

// 卡片右下角那个「更多」菜单，发布、暂停、删除都在这里
async function onCommand(mingLing: string, biaoDan: Record<string, any>) {
  try {
    if (mingLing === 'publish') {
      await formApi.publish(biaoDan.id, {})
      ElMessage.success('已发布')
    } else if (mingLing === 'pause') {
      await formApi.pause(biaoDan.id)
      ElMessage.success('已暂停')
    } else if (mingLing === 'resume') {
      await formApi.resume(biaoDan.id)
      ElMessage.success('已恢复')
    } else if (mingLing === 'duplicate') {
      await formApi.duplicate(biaoDan.id)
      ElMessage.success('已复制')
    } else if (mingLing === 'delete') {
      // 删除前必须让用户确认一下，误删了可没法恢复
      await ElMessageBox.confirm(`确定删除「${biaoDan.name}」吗？`, '提示', { type: 'warning' })
      await formApi.remove(biaoDan.id)
      ElMessage.success('已删除')
    } else if (mingLing === 'link') {
      // 分享链接是单独一个弹窗，这里先把当前表单记下来
      dangQianBiaoDan.value = biaoDan
      createdLink.value = null
      link.name = `${biaoDan.name} 填报链接`
      linkVisible.value = true
      return
    }
    await load()
  } catch (cuoWu: any) {
    ElMessage.error(cuoWu?.message || '操作失败')
  }
}

async function createLink() {
  try {
    // 链接的密码留空就传 undefined，别传空串，后端会当成设置了空密码
    let miMa: string | undefined = undefined
    if (link.password) {
      miMa = link.password
    }
    const jieGuo = await formApi.createLink(dangQianBiaoDan.value.id, {
      name: link.name,
      maxUses: link.maxUses,
      password: miMa
    })
    createdLink.value = jieGuo as Record<string, any>
    ElMessage.success('链接已生成')
  } catch (cuoWu: any) {
    ElMessage.error(cuoWu?.message || '生成失败')
  }
}

onMounted(load)
</script>

<style scoped>
.grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(310px, 1fr)); gap: 14px; }
.form-card { border: 1px solid var(--line); border-radius: 10px; padding: 16px; background: #fff; }
.form-card:hover { border-color: #bfdbfe; box-shadow: var(--shadow); }
.grow { flex: 1; min-width: 0; }
.icon { width: 34px; height: 34px; border-radius: 9px; background: #eff6ff; color: var(--brand); display: grid; place-items: center; }
.desc { color: var(--muted); font-size: 12px; margin: 12px 0; min-height: 32px; line-height: 1.6; }
.meta { display: flex; gap: 10px; align-items: center; font-size: 12px; color: var(--muted); margin-bottom: 12px; }
.actions { display: flex; flex-wrap: wrap; gap: 6px; border-top: 1px dashed var(--line); padding-top: 12px; }
</style>
