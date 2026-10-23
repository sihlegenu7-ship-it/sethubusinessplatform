import vue from '@vitejs/plugin-vue'
import { defineConfig, loadEnv } from 'vite'

export default defineConfig(({ command, mode }) => {
  // Netlify sets NETLIFY=true. Stop a deploy that would ship a site talking to localhost.
  if (command === 'build' && process.env.NETLIFY === 'true') {
    const env = loadEnv(mode, process.cwd(), 'VITE_')
    const apiUrl = env.VITE_API_BASE_URL ?? ''
    if (!/^https:\/\//.test(apiUrl) || /localhost|127\.0\.0\.1/.test(apiUrl)) {
      throw new Error('VITE_API_BASE_URL must be set to the public https backend URL (e.g. https://<service>.onrender.com/api) in Netlify.')
    }
    if (!env.VITE_STUDIO_WHATSAPP_NUMBER) {
      console.warn('VITE_STUDIO_WHATSAPP_NUMBER is not set: WhatsApp sharing will ask customers to choose a chat.')
    }
  }

  return {
    plugins: [vue()],
    server: {
      host: '0.0.0.0',
      port: 5173,
    },
  }
})
