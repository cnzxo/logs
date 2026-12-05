<template>
  <div class="admin-view">
    <!-- Stats Cards -->
    <el-row :gutter="16" class="stats-row">
      <el-col :span="8">
        <el-card shadow="never" class="stat-card">
          <div class="stat-label">总记录数</div>
          <div class="stat-value">{{ stats.total_records?.toLocaleString() ?? '-' }}</div>
        </el-card>
      </el-col>
      <el-col :span="8">
        <el-card shadow="never" class="stat-card">
          <div class="stat-label">数据存储量</div>
          <div class="stat-value">{{ stats.total_size ?? '-' }}</div>
        </el-card>
      </el-col>
      <el-col :span="8">
        <el-card shadow="never" class="stat-card">
          <div class="stat-label">数据文件数</div>
          <div class="stat-value">{{ stats.file_count ?? '-' }}</div>
        </el-card>
      </el-col>
    </el-row>

    <!-- Import Section -->
    <el-card shadow="never" class="import-card">
      <template #header>
        <div class="card-header">
          <span>数据导入</span>
          <el-button
            type="primary"
            :icon="Upload"
            :loading="importing"
            :disabled="importing"
            @click="handleImport"
          >
            {{ importing ? '导入中…' : '一键导入 data 目录' }}
          </el-button>
        </div>
      </template>

      <div class="import-tip" v-if="!importing">
        <el-icon :size="16"><InfoFilled /></el-icon>
        <span>点击按钮将自动扫描 data 目录下的所有 .txt 文件并导入到数据库。已存在的数据将被清空后重新导入。</span>
      </div>

      <el-alert
        v-if="importResult"
        :title="importResult"
        :type="importResultType"
        show-icon
        :closable="false"
        style="margin-bottom: 16px"
      />
    </el-card>

    <!-- Import Logs -->
    <el-card shadow="never" class="logs-card">
      <template #header>
        <div class="card-header">
          <span>导入历史</span>
          <el-button :icon="Refresh" @click="fetchLogs" :loading="logsLoading" size="small">
            刷新
          </el-button>
        </div>
      </template>

      <el-table :data="logs" v-loading="logsLoading" stripe size="default">
        <el-table-column prop="id" label="ID" width="70" />
        <el-table-column prop="status" label="状态" width="110">
          <template #default="{ row }">
            <el-tag v-if="row.status === 'running'" type="warning" size="small">
              <el-icon class="is-loading"><Loading /></el-icon> 导入中
            </el-tag>
            <el-tag v-else-if="row.status === 'success'" type="success" size="small">成功</el-tag>
            <el-tag v-else-if="row.status === 'failed'" type="danger" size="small">失败</el-tag>
            <el-tag v-else type="info" size="small">等待中</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="inserted_rows" label="导入行数" width="110">
          <template #default="{ row }">
            {{ row.inserted_rows?.toLocaleString() ?? '-' }}
          </template>
        </el-table-column>
        <el-table-column prop="started_at" label="开始时间" width="180">
          <template #default="{ row }">
            {{ formatTime(row.started_at) }}
          </template>
        </el-table-column>
        <el-table-column prop="finished_at" label="完成时间" width="180">
          <template #default="{ row }">
            {{ formatTime(row.finished_at) }}
          </template>
        </el-table-column>
        <el-table-column prop="error_message" label="错误信息" min-width="200">
          <template #default="{ row }">
            <el-tooltip
              v-if="row.error_message"
              :content="row.error_message"
              placement="left"
              :show-after="300"
            >
              <el-text type="danger" truncated style="max-width: 300px">
                {{ row.error_message }}
              </el-text>
            </el-tooltip>
            <span v-else style="color: #94a3b8">-</span>
          </template>
        </el-table-column>
      </el-table>

      <div class="pagination-wrap" v-if="logsTotal > logsPageSize">
        <el-pagination
          v-model:current-page="logsPage"
          :page-size="logsPageSize"
          :total="logsTotal"
          layout="prev, pager, next"
          @current-change="fetchLogs"
          background
          size="small"
        />
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, onUnmounted } from 'vue'
import { Upload, Refresh, InfoFilled, Loading } from '@element-plus/icons-vue'
import { getStats, startImport, getImportLogs, getImportLogDetail } from '../api'
import { ElMessage } from 'element-plus'

const stats = reactive({ total_records: 0, total_size: '', file_count: 0 })
const importing = ref(false)
const importResult = ref('')
const importResultType = ref('success')
const logs = ref([])
const logsTotal = ref(0)
const logsPage = ref(1)
const logsPageSize = ref(10)
const logsLoading = ref(false)

let pollTimer = null

async function fetchStats() {
  try {
    const res = await getStats()
    Object.assign(stats, res.data)
  } catch (e) {
    ElMessage.error('获取统计信息失败')
  }
}

async function fetchLogs() {
  logsLoading.value = true
  try {
    const res = await getImportLogs({ page: logsPage.value, page_size: logsPageSize.value })
    logs.value = res.data.logs
    logsTotal.value = res.data.total
  } catch (e) {
    ElMessage.error('获取导入日志失败')
  } finally {
    logsLoading.value = false
  }
}

async function handleImport() {
  importing.value = true
  importResult.value = ''
  try {
    const res = await startImport()
    const logId = res.data.log_id
    importResult.value = `导入任务已启动 (ID: ${logId})，正在后台处理…`
    importResultType.value = 'success'
    ElMessage.success('导入任务已启动')

    // Poll for completion
    await pollImportStatus(logId)
  } catch (e) {
    importResult.value = '启动导入失败: ' + (e.response?.data?.detail || e.message)
    importResultType.value = 'error'
  } finally {
    importing.value = false
  }
}

async function pollImportStatus(logId) {
  const maxRetries = 120
  let retries = 0

  pollTimer = setInterval(async () => {
    retries++
    try {
      const res = await getImportLogDetail(logId)
      const log = res.data

      if (log.status === 'success') {
        clearInterval(pollTimer)
        importResult.value = `导入完成！共导入 ${log.inserted_rows?.toLocaleString() ?? 0} 条记录`
        importResultType.value = 'success'
        ElMessage.success('数据导入完成')
        await fetchStats()
        await fetchLogs()
      } else if (log.status === 'failed') {
        clearInterval(pollTimer)
        importResult.value = `导入失败: ${log.error_message || '未知错误'}`
        importResultType.value = 'error'
        ElMessage.error('数据导入失败')
        await fetchLogs()
      }

      if (retries >= maxRetries) {
        clearInterval(pollTimer)
        importResult.value = '导入超时，请查看日志确认状态'
        importResultType.value = 'warning'
        await fetchLogs()
      }
    } catch (e) {
      clearInterval(pollTimer)
    }
  }, 2000)
}

function formatTime(t) {
  if (!t) return '-'
  return new Date(t).toLocaleString('zh-CN')
}

onMounted(() => {
  fetchStats()
  fetchLogs()
})

onUnmounted(() => {
  if (pollTimer) clearInterval(pollTimer)
})
</script>

<style scoped>
.admin-view {
  max-width: 1400px;
}

.stats-row {
  margin-bottom: 16px;
}

.stat-card {
  text-align: center;
}

.stat-label {
  font-size: 13px;
  color: #94a3b8;
  margin-bottom: 8px;
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

.stat-value {
  font-size: 28px;
  font-weight: 700;
  color: #1e293b;
  font-variant-numeric: tabular-nums;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 15px;
  font-weight: 600;
  color: #1e293b;
}

.import-card {
  margin-bottom: 16px;
}

.import-tip {
  display: flex;
  align-items: center;
  gap: 8px;
  color: #64748b;
  font-size: 13px;
  padding: 12px 0;
  border-bottom: 1px solid #f1f5f9;
  margin-bottom: 8px;
}

.import-tip .el-icon {
  color: #6366f1;
  flex-shrink: 0;
}

.logs-card {
  margin-bottom: 16px;
}

.pagination-wrap {
  margin-top: 16px;
  display: flex;
  justify-content: center;
}

.is-loading {
  animation: rotating 1.5s linear infinite;
}

@keyframes rotating {
  from { transform: rotate(0deg); }
  to { transform: rotate(360deg); }
}
</style>