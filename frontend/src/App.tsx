import { BrowserRouter as Router, Routes, Route } from 'react-router-dom'
import { Toaster } from '@/components/ui/toaster'
import Home from '@/pages/Home'
import Settings from '@/pages/Settings'
import Playbooks from '@/pages/Playbooks'

function App() {
  return (
    <Router>
      <div className="min-h-screen bg-background">
        <Routes>
          <Route path="/" element={<Home />} />
          <Route path="/settings" element={<Settings />} />
          <Route path="/playbooks" element={<Playbooks />} />
        </Routes>
        <Toaster />
      </div>
    </Router>
  )
}

export default App


