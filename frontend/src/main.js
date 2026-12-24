import { createApp } from 'vue'
import '@fontsource-variable/anek-latin/wdth.css'
import './style.css'
import App from './App.vue'
import router from './router'
import { loadMeta, refreshSession } from './services/api'
import { startServiceWorker } from './services/pwa'

createApp(App).use(router).mount('#app')

loadMeta()
refreshSession()
startServiceWorker()
