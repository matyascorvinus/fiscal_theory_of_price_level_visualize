import { createRouter, createWebHashHistory, type RouteRecordRaw } from 'vue-router'
import { CHAPTERS } from '../theme/anthropic'

const chapterModules = import.meta.glob('../chapters/*.vue')

const routes: RouteRecordRaw[] = [
  { path: '/', redirect: '/ch/introduction' },
  ...CHAPTERS.map(ch => ({
    path: `/ch/${ch.slug}`,
    name: ch.component,
    component: chapterModules[`../chapters/${ch.component}.vue`],
    meta: { chapter: ch.id, title: ch.title },
  })),
]

const router = createRouter({
  history: createWebHashHistory(),
  routes,
  scrollBehavior: () => ({ top: 0 }),
})

export default router
