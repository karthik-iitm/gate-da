import {defineConfig} from 'astro/config'
import react from '@astrojs/react'
import tailwind from '@tailwindcss/vite'
export default defineConfig({base:process.env.BASE_PATH||'/',integrations:[react()],vite:{plugins:[tailwind()]}})
