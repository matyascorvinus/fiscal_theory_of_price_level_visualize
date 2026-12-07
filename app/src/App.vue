<script setup lang="ts">
import { ref, computed } from 'vue'
import { useRoute } from 'vue-router'
import { chapters, partColors } from './theme/anthropic'
import NotationHelper from './components/NotationHelper.vue'

const route = useRoute()
const sidebarOpen = ref(true)

const parts = computed(() => {
  const map = new Map<string, typeof chapters>()
  for (const ch of chapters) {
    if (!map.has(ch.part)) map.set(ch.part, [])
    map.get(ch.part)!.push(ch)
  }
  return map
})

function isActive(chRoute: string) {
  return route.path === chRoute
}
</script>

<template>
  <div class="app-shell">
    <aside class="sidebar" :class="{ collapsed: !sidebarOpen }">
      <div class="sidebar-header">
        <div class="logo">
          <span class="logo-icon">₣</span>
          <div v-if="sidebarOpen" class="logo-text">
            <span class="logo-title">FTPL Visualize</span>
            <span class="logo-sub">Cochrane · 2023</span>
          </div>
        </div>
        <button class="collapse-btn" @click="sidebarOpen = !sidebarOpen" :title="sidebarOpen ? 'Collapse' : 'Expand'">
          {{ sidebarOpen ? '◀' : '▶' }}
        </button>
      </div>

      <nav class="nav-tree" v-if="sidebarOpen">
        <template v-for="[part, chs] in parts" :key="part">
          <div class="part-label" :style="{ color: partColors[part] }">{{ part }}</div>
          <router-link
            v-for="ch in chs"
            :key="ch.id"
            :to="ch.route"
            class="nav-item"
            :class="{ active: isActive(ch.route) }"
          >
            <span class="ch-num">{{ ch.id === 0 ? 'Intro' : ch.id === 26 ? 'App.' : `Ch.${ch.id}` }}</span>
            <span class="ch-title">{{ ch.title }}</span>
          </router-link>
        </template>
      </nav>

      <nav class="nav-icons" v-else>
        <router-link
          v-for="ch in chapters"
          :key="ch.id"
          :to="ch.route"
          class="nav-icon-item"
          :class="{ active: isActive(ch.route) }"
          :title="ch.title"
          :style="{ color: isActive(ch.route) ? 'var(--accent)' : partColors[ch.part] }"
        >
          {{ ch.id === 26 ? 'A' : ch.id }}
        </router-link>
      </nav>
    </aside>

    <main class="main-content">
      <router-view v-slot="{ Component }">
        <transition name="fade" mode="out-in">
          <component :is="Component" />
        </transition>
      </router-view>
    </main>

    <NotationHelper />
  </div>
</template>

<style scoped>
.app-shell {
  display: flex;
  height: 100vh;
  overflow: hidden;
  background: var(--bg);
}

.sidebar {
  width: var(--sidebar-w);
  min-width: var(--sidebar-w);
  background: var(--panel);
  border-right: 1px solid var(--border);
  display: flex;
  flex-direction: column;
  transition: width 0.2s ease, min-width 0.2s ease;
  overflow: hidden;
}
.sidebar.collapsed {
  width: 48px;
  min-width: 48px;
}

.sidebar-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 16px 12px 12px;
  border-bottom: 1px solid var(--border);
  gap: 8px;
  flex-shrink: 0;
}

.logo {
  display: flex;
  align-items: center;
  gap: 10px;
  overflow: hidden;
}
.logo-icon {
  font-size: 22px;
  color: var(--accent);
  flex-shrink: 0;
  line-height: 1;
}
.logo-text {
  display: flex;
  flex-direction: column;
  min-width: 0;
}
.logo-title {
  font-size: 13px;
  font-weight: 600;
  color: var(--text);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
.logo-sub {
  font-size: 11px;
  color: var(--muted);
  font-family: var(--font-mono);
}

.collapse-btn {
  background: none;
  border: 1px solid var(--border);
  color: var(--muted);
  cursor: pointer;
  border-radius: 4px;
  padding: 3px 7px;
  font-size: 10px;
  flex-shrink: 0;
  transition: color 0.15s, border-color 0.15s;
}
.collapse-btn:hover {
  color: var(--text);
  border-color: var(--dim);
}

.nav-tree {
  flex: 1;
  overflow-y: auto;
  padding: 8px 0 16px;
}

.part-label {
  font-size: 10px;
  font-weight: 700;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  padding: 12px 14px 4px;
  opacity: 0.8;
}

.nav-item {
  display: flex;
  align-items: baseline;
  gap: 8px;
  padding: 5px 14px;
  text-decoration: none;
  color: var(--muted);
  font-size: 12.5px;
  border-left: 2px solid transparent;
  transition: color 0.15s, background 0.15s, border-color 0.15s;
  line-height: 1.4;
}
.nav-item:hover {
  color: var(--text);
  background: var(--highlight);
}
.nav-item.active {
  color: var(--accent);
  border-left-color: var(--accent);
  background: var(--highlight);
}

.ch-num {
  font-family: var(--font-mono);
  font-size: 10px;
  color: var(--dim);
  flex-shrink: 0;
  min-width: 38px;
}
.nav-item.active .ch-num {
  color: var(--accent-dark);
}

.ch-title {
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.nav-icons {
  flex: 1;
  overflow-y: auto;
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 8px 0;
  gap: 2px;
}
.nav-icon-item {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 32px;
  height: 26px;
  border-radius: 4px;
  font-family: var(--font-mono);
  font-size: 10px;
  font-weight: 600;
  text-decoration: none;
  transition: background 0.15s;
}
.nav-icon-item:hover {
  background: var(--highlight);
}
.nav-icon-item.active {
  background: var(--highlight);
  color: var(--accent) !important;
}

.main-content {
  flex: 1;
  overflow-y: auto;
  background: var(--bg);
}
</style>
