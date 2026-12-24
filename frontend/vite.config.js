import { createHash } from 'node:crypto'
import { readFileSync, readdirSync } from 'node:fs'
import { fileURLToPath, URL } from 'node:url'

import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import vueDevTools from 'vite-plugin-vue-devtools'

const here = (path) => fileURLToPath(new URL(path, import.meta.url))

// Writes /sw.js with the list of files of this build. Its version changes when any of them changes.
function serviceWorker() {
  return {
    name: 'service-worker',
    apply: 'build',
    generateBundle: {
      order: 'post',
      handler(_options, bundle) {
        const publicFiles = readdirSync(here('./public')).filter((name) => /\.(svg|png|webmanifest)$/.test(name))
        const built = Object.values(bundle).filter((file) => /\.(js|css|html)$|-latin-wdth.*woff2$/.test(file.fileName))
        const version = createHash('sha256')
        for (const file of built) version.update(file.fileName).update(file.code || file.source)
        for (const name of publicFiles) version.update(readFileSync(here(`./public/${name}`)))
        const template = readFileSync(here('./src/sw.js'), 'utf8')
        version.update(template)

        const files = ['/', ...built.map((file) => `/${file.fileName}`), ...publicFiles.map((name) => `/${name}`)]
        this.emitFile({
          type: 'asset',
          fileName: 'sw.js',
          source: template
            .replace('__VERSION__', version.digest('hex').slice(0, 12))
            .replace('__FILES__', JSON.stringify(files.filter((file) => file !== '/index.html'))),
        })
      },
    },
  }
}

// https://vite.dev/config/
export default defineConfig({
  plugins: [vue(), vueDevTools(), serviceWorker()],
  resolve: {
    alias: {
      '@': here('./src'),
    },
  },
  define: {
    // Lets the login page offer the demo before the API has answered for the first time.
    __DEMO__: JSON.stringify(['1', 'true', 'yes'].includes((process.env.DEMO || '').toLowerCase())),
  },
  server: {
    port: 5173,
    // One address for the app and the API, as it is online.
    proxy: { '/api': process.env.API_URL || 'http://127.0.0.1:5000' },
  },
})
