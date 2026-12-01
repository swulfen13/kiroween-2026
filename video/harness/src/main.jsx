// Rendert die echte Dashboard-Komponente ohne nachgebauten Crew-Rahmen (nichts vortäuschen).
import { createRoot } from 'react-dom/client'
import App from '../../../ui/src/App.tsx'
createRoot(document.getElementById('root')).render(<App />)
