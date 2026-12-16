import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'

const inDocker = process.env.CHOKIDAR_USEPOLLING === 'true'

export default defineConfig({
  plugins: [vue()],
  server: {
    host: '0.0.0.0',
    port: 8080,
    strictPort: true,
    watch: inDocker ? { usePolling: true, interval: 300 } : undefined,
    hmr: inDocker ? { host: 'localhost', clientPort: 8080 } : undefined,
    proxy: {
      '/api': {
        target: process.env.VITE_API_PROXY || 'http://127.0.0.1:8000',
        changeOrigin: true,
      },
    },
  },
})
