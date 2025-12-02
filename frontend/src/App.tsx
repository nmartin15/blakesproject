import { BrowserRouter, Routes, Route } from 'react-router-dom'
import Discover from './pages/Discover'
import Dashboard from './pages/Dashboard'
import Analytics from './pages/Analytics'
import Layout from './components/Layout'

function App() {
  return (
    <BrowserRouter>
      <Layout>
        <Routes>
          <Route path="/" element={<Dashboard />} />
          <Route path="/discover" element={<Discover />} />
          <Route path="/dashboard" element={<Dashboard />} />
          <Route path="/analytics" element={<Analytics />} />
        </Routes>
      </Layout>
    </BrowserRouter>
  )
}

export default App

