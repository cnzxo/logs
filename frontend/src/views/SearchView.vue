<template>
  <div class="search-view">
    <el-card class="search-card" shadow="never">
      <el-form :model="form" inline>
        <el-form-item label="Host">
          <el-input
            v-model="form.host"
            placeholder="输入 host 关键词模糊搜索…"
            clearable
            style="width: 360px"
            @keyup.enter="doSearch(1)"
          />
        </el-form-item>
        <el-form-item label="Username">
          <el-input
            v-model="form.username"
            placeholder="输入用户名关键词模糊搜索…"
            clearable
            style="width: 280px"
            @keyup.enter="doSearch(1)"
          />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" :icon="Search" @click="doSearch(1)" :loading="loading">
            搜索
          </el-button>
          <el-button @click="handleReset">清空</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <el-card shadow="never" v-if="total > 0 || searched">
      <template #header>
        <div class="results-header">
          <span v-if="total > 0">
            找到 <strong style="color: #6366f1">{{ total.toLocaleString() }}</strong> 条结果
            <span style="color: #94a3b8; margin-left: 8px">
              (第 {{ (page - 1) * pageSize + 1 }}-{{ Math.min(page * pageSize, total) }} 条)
            </span>
          </span>
          <span v-else style="color: #94a3b8">未找到匹配结果</span>
        </div>
      </template>

      <el-table
        :data="rows"
        v-loading="loading"
        stripe
        style="width: 100%"
        max-height="calc(100vh - 340px)"
        size="default"
      >
        <el-table-column prop="host" label="Host" min-width="280">
          <template #default="{ row }">
            <span class="field-host">{{ row.host }}</span>
            <el-button link type="primary" size="small" @click="copy(row.host)" class="copy-btn">
              复制
            </el-button>
          </template>
        </el-table-column>
        <el-table-column prop="username" label="Username" min-width="180">
          <template #default="{ row }">
            <span class="field-username">{{ row.username }}</span>
            <el-button link type="primary" size="small" @click="copy(row.username)" class="copy-btn">
              复制
            </el-button>
          </template>
        </el-table-column>
        <el-table-column prop="password" label="Password" min-width="220">
          <template #default="{ row }">
            <span class="field-password">{{ row.password }}</span>
            <el-button link type="primary" size="small" @click="copy(row.password)" class="copy-btn">
              复制
            </el-button>
          </template>
        </el-table-column>
      </el-table>

      <div class="pagination-wrap" v-if="total > pageSize">
        <el-pagination
          v-model:current-page="page"
          :page-size="pageSize"
          :total="total"
          :page-sizes="[30, 50, 100, 200]"
          layout="total, sizes, prev, pager, next, jumper"
          @current-change="doSearch"
          @size-change="onSizeChange"
          background
        />
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'
import { Search } from '@element-plus/icons-vue'
import { search } from '../api'
import { ElMessage } from 'element-plus'

const form = reactive({ host: '', username: '' })
const rows = ref([])
const total = ref(0)
const page = ref(1)
const pageSize = ref(50)
const loading = ref(false)
const searched = ref(false)

async function doSearch(p) {
  if (!form.host.trim() && !form.username.trim()) {
    ElMessage.warning('请至少输入一个搜索条件')
    return
  }
  page.value = p
  loading.value = true
  searched.value = true
  try {
    const res = await search({
      host: form.host,
      username: form.username,
      page: page.value,
      page_size: pageSize.value,
    })
    total.value = res.data.total
    rows.value = res.data.rows
  } catch (e) {
    ElMessage.error('搜索请求失败: ' + (e.response?.data?.detail || e.message))
  } finally {
    loading.value = false
  }
}

function onSizeChange(size) {
  pageSize.value = size
  doSearch(1)
}

function handleReset() {
  form.host = ''
  form.username = ''
  rows.value = []
  total.value = 0
  page.value = 1
  searched.value = false
}

async function copy(text) {
  await navigator.clipboard.writeText(text)
  ElMessage.success('已复制到剪贴板')
}
</script>

<style scoped>
.search-view {
  max-width: 1400px;
}

.search-card {
  margin-bottom: 16px;
}

.results-header {
  font-size: 14px;
  color: #475569;
}

.field-host {
  font-family: 'SF Mono', 'Cascadia Code', 'Fira Code', monospace;
  font-size: 12px;
  color: #2563eb;
  word-break: break-all;
}

.field-username {
  font-family: 'SF Mono', 'Cascadia Code', 'Fira Code', monospace;
  font-size: 12px;
  color: #059669;
  word-break: break-all;
}

.field-password {
  font-family: 'SF Mono', 'Cascadia Code', 'Fira Code', monospace;
  font-size: 12px;
  color: #d97706;
  word-break: break-all;
}

.copy-btn {
  margin-left: 6px;
  opacity: 0;
  transition: opacity 0.2s;
}

.el-table__row:hover .copy-btn {
  opacity: 1;
}

.pagination-wrap {
  margin-top: 16px;
  display: flex;
  justify-content: center;
}
</style>