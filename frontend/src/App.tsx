import { useEffect, useState } from 'react'
import LandingPage from './pages/LandingPage'
import DetectionPage from './pages/DetectionPage'

export default function App() {
  const [route, setRoute] = useState(() => window.location.pathname)

  useEffect(() => {
    const onPopState = () => setRoute(window.location.pathname)
    window.addEventListener('popstate', onPopState)
    return () => window.removeEventListener('popstate', onPopState)
  }, [])

  useEffect(() => {
    document.title = route === '/detection' ? 'CropAI | Detection' : 'CropAI'
  }, [route])

  const navigate = (path: string) => {
    window.history.pushState({}, '', path)
    setRoute(path)
  }

  return route === '/detection' ? <DetectionPage onBack={() => navigate('/')} /> : <LandingPage onNavigate={navigate} />
}
