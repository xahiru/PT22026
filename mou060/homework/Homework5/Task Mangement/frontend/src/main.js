import { createApp } from 'vue'
import App from './App.vue'
import router from './router'
import { initTheme } from './composables/useTheme'
import { restoreSession } from './stores/auth'
import './styles/tokens.css'
import './styles/base.css'
import './styles/components.css'

initTheme()
await restoreSession()

createApp(App).use(router).mount('#app')
