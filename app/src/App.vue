<script setup lang="ts">
import { ref } from 'vue'
import { RouterLink, RouterView } from 'vue-router'
import { CHAPTERS, PARTS, getPartColor } from './theme/anthropic'

const collapsed = ref(false)
</script>

<template>
  <aside class="sidebar" :class="{ collapsed }">
    <div class="sidebar-header">
      <button class="sidebar-toggle" @click="collapsed = !collapsed">
        {{ collapsed ? '▸' : '◂' }}
      </button>
      <span v-show="!collapsed" class="sidebar-title">FTPL Visualize</span>
    </div>
    <nav v-show="!collapsed" class="sidebar-nav">
      <div v-for="part in PARTS" :key="part.id" class="part-group">
        <div class="part-label" :style="{ color: part.color }">{{ part.title }}</div>
        <RouterLink
          v-for="ch in part.chapters.map(id => CHAPTERS[id])"
          :key="ch.id"
          :to="`/ch/${ch.slug}`"
          class="nav-link"
          :style="{ borderLeftColor: $route.meta.chapter === ch.id ? getPartColor(ch.id) : 'transparent' }"
        >
          <span class="nav-ch-num" :style="{ background: getPartColor(ch.id) }">
            {{ ch.id }}
          </span>
          {{ ch.title }}
        </RouterLink>
      </div>
    </nav>
  </aside>
  <main class="main-content">
    <RouterView />
  </main>
</template>
