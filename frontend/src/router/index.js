import { createRouter, createWebHashHistory } from 'vue-router'

const routes = [
  {
    path: '/',
    component: () => import('./layouts/MainLayout.vue'),
    redirect: '/search',
    children: [
      {
        path: 'search',
        name: 'Search',
        component: () => import('./views/SearchView.vue'),
        meta: { title: '数据查询' },
      },
      {
        path: 'admin',
        name: 'Admin',
        component: () => import('./views/AdminView.vue'),
        meta: { title: '管理后台' },
      },
    ],
  },
]

const router = createRouter({
  history: createWebHashHistory(),
  routes,
})

export default router