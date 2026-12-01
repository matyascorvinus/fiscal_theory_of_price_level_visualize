import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'

// https://vite.dev/config/
export default defineConfig({
  // Relative asset paths so the build works under GitHub Pages' /<repo>/ subpath
  // (routing is hash-based, so no server rewrites are needed).
  base: './',
  plugins: [vue()],
})
