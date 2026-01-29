import { Routes, Route } from "react-router-dom"
import { useEffect, useState } from "react"
import Home from "./pages/Home"
import Upload from "./pages/Upload_"
import Results from "./pages/Results"

function App() {
    const [dark, setDark] = useState(true)

    useEffect(() => {
        document.body.className = dark ? "" : "light"
    }, [dark])

    return (
        <Routes>
            <Route path="/" element={<Home dark={dark} toggleDark={() => setDark(!dark)} />} />
            <Route path="/upload" element={<Upload dark={dark} toggleDark={() => setDark(!dark)} />} />
            <Route path="/results" element={<Results dark={dark} toggleDark={() => setDark(!dark)}  />} />
        </Routes>
    )
}

export default App
