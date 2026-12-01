// Zeigt die ECHTE Dashboard-Komponente (ui/src/App.tsx) außerhalb von Kiro Crew – nur fürs Demo-Video.
// Das Crew-SDK wird durch eine kleine Attrappe ersetzt, die die exportierten Laufdaten liefert.
import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import { fileURLToPath } from 'node:url'
const here = (p) => fileURLToPath(new URL(p, import.meta.url))
export default defineConfig({
  plugins: [react()],
  resolve: { alias: [
    { find: '@kirocrew/app-sdk/ui', replacement: here('./src/sdk-ui.jsx') },
    { find: '@kirocrew/app-sdk', replacement: here('./src/sdk.js') },
  ] },
  server: { fs: { allow: ['..', '../..'] } },
})
