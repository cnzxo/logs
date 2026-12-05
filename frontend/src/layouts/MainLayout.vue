<template>
  <el-container class="layout">
    <el-aside width="220px">
      <div class="logo">
        <el-icon :size="24"><Monitor /></el-icon>
        <span>AIAQ Dashboard</span>
      </div>
      <el-menu
        :default-active="activeMenu"
        router
        background-color="#0f1419"
        text-color="#8b8fa3"
        active-text-color="#6366f1"
      >
        <el-menu-item index="/search">
          <el-icon><Search /></el-icon>
          <span>数据查询</span>
        </el-menu-item>
        <el-menu-item index="/admin">
          <el-icon><Setting /></el-icon>
          <span>管理后台</span>
        </el-menu-item>
      </el-menu>
    </el-aside>
    <el-container>
      <el-header class="header">
        <span class="title">{{ route.meta.title }}</span>
      </el-header>
      <el-main class="main">
        <router-view />
      </el-main>
    </el-container>
  </el-container>
</template>

<script setup>
import { computed } from 'vue'
import { useRoute } from 'vue-router'

const route = useRoute()
const activeMenu = computed(() => route.path)
</script>

<style scoped>
.layout {
  height: 100vh;
}

.el-aside {
  background-color: #0f1419;
  border-right: 1px solid #1e293b;
  overflow: hidden;
}

.logo {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 20px 20px 16px;
  color: #e2e8f0;
  font-size: 16px;
  font-weight: 700;
  border-bottom: 1px solid #1e293b;
  margin-bottom: 8px;
}

.logo .el-icon {
  color: #6366f1;
}

.el-menu {
  border-right: none;
}

.el-menu-item {
  font-size: 14px;
}

.header {
  background: #ffffff;
  border-bottom: 1px solid #e5e7eb;
  display: flex;
  align-items: center;
  padding: 0 24px;
  height: 56px;
}

.header .title {
  font-size: 16px;
  font-weight: 600;
  color: #1e293b;
}

.main {
  background: #f1f5f9;
  padding: 24px;
  min-height: calc(100vh - 56px);
}
</style>