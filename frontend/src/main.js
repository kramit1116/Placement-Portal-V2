import { createApp } from 'vue'
import App from './App.vue'
import router from './router'
import "./style.css"
import 'bootstrap/dist/css/bootstrap.min.css'
import 'bootstrap-icons/font/bootstrap-icons.css' 
// Milestone-PPA-V2 Responsive-PWA
const app = createApp(App)

app.use(router)

app.mount('#app')
