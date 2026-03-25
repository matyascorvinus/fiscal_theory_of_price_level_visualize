<script setup lang="ts">
import { ref } from 'vue'

defineProps<{
  items: string[]
}>()

const open = ref(true)
</script>

<template>
  <div class="ki-panel">
    <button class="ki-toggle" @click="open = !open">
      <span class="ki-arrow">{{ open ? '▾' : '▸' }}</span>
      <span class="ki-label">KEY INTUITIONS</span>
    </button>
    <transition name="ki-expand">
      <ul v-if="open" class="ki-list">
        <li v-for="(item, i) in items" :key="i" class="ki-item">{{ item }}</li>
      </ul>
    </transition>
  </div>
</template>

<style scoped>
.ki-panel {
  margin-top: 18px;
  border: 1px solid rgba(193, 95, 60, 0.25);
  border-left: 3px solid #C15F3C;
  border-radius: 0 8px 8px 0;
  background: rgba(193, 95, 60, 0.06);
  overflow: hidden;
}
.ki-toggle {
  display: flex;
  align-items: center;
  gap: 8px;
  width: 100%;
  padding: 9px 16px;
  background: none;
  border: none;
  cursor: pointer;
  color: #C15F3C;
  font-size: 0.72rem;
  font-weight: 700;
  letter-spacing: 0.13em;
  text-align: left;
}
.ki-toggle:hover { background: rgba(193, 95, 60, 0.09); }
.ki-arrow { font-size: 0.85rem; line-height: 1; }
.ki-list {
  margin: 0;
  padding: 2px 16px 14px 32px;
  list-style: disc;
}
.ki-item {
  color: var(--text-secondary, #9ca3af);
  font-size: 0.875rem;
  line-height: 1.65;
  margin-bottom: 7px;
}
.ki-item:last-child { margin-bottom: 0; }
.ki-expand-enter-active,
.ki-expand-leave-active { transition: opacity 0.18s ease; }
.ki-expand-enter-from,
.ki-expand-leave-to { opacity: 0; }
</style>
