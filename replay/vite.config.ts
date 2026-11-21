import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// base './' – die Seite funktioniert in jedem Unterordner/auf jeder Subdomain (Hostinger)
export default defineConfig({ plugins: [react()], base: './', server: { fs: { allow: ['..'] } } })
