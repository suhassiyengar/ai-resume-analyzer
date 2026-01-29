import { useEffect, useState } from "react"
import { useNavigate } from "react-router-dom"
import "../styles/upload.css"

function Upload({ dark, toggleDark }) {
    const [roles, setRoles] = useState([])
    const [query, setQuery] = useState("")
    const [selectedRole, setSelectedRole] = useState("")
    const [file, setFile] = useState(null)
    
    // 1. Add state to track if input is focused
    const [isFocused, setIsFocused] = useState(false) 
    
    const navigate = useNavigate()

    useEffect(() => {
        fetch("http://127.0.0.1:5000/roles")
            .then(r => r.json())
            .then(d => setRoles(d.roles))
            .catch(err => console.log("Error fetching roles:", err))
    }, [])

    function analyze(e) {
        e.preventDefault()

        if (!file || !selectedRole) {
            alert("Select role and resume")
            return
        }

        const fd = new FormData()
        fd.append("resume", file)
        fd.append("role", selectedRole)

        fetch("http://127.0.0.1:5000/analyze", {
            method: "POST",
            body: fd
        })
            .then(r => {
                if (!r.ok) throw new Error("Analyze failed")
                return r.json()
            })
            .then(data => {
                navigate("/results", { state: data })
            })
            .catch(err => {
                console.error(err)
                alert("Error analyzing resume")
            })
    }

    const filtered = roles
        .filter(r => r.toLowerCase().includes(query.toLowerCase()))
        .slice(0, 6)

    return (
        <>
            <div className="navbar">
                <div 
                    className="nav-left" 
                    onClick={() => navigate("/")}
                    style={{ cursor: "pointer" }}
                >
                    Aira
                </div>
                <div className="nav-right">
                    <button className="nav-btn" onClick={toggleDark}>
                        MODE: {dark ? "DARK" : "LIGHT"}
                    </button>
                </div>
            </div>

            <div className={dark ? "upload-page" : "upload-page light-mode"}>
                <form className="upload-shell" onSubmit={analyze}>
                    
                    {/* 2. Update Input to handle Focus/Blur */}
                    <input
                        className="upload-input"
                        placeholder="Search job role"
                        value={query}
                        onFocus={() => setIsFocused(true)}
                        onBlur={() => {
                            // Delay hiding to allow clicking on the item
                            setTimeout(() => setIsFocused(false), 200)
                        }}
                        onChange={e => {
                            setQuery(e.target.value)
                            setSelectedRole("")
                        }}
                    />

                    {/* 3. Update Condition: Show if focused OR has query */}
                    {(isFocused || query) && filtered.length > 0 && (
                        <div className="role-dropdown">
                            {filtered.map(role => (
                                <div
                                    key={role}
                                    className="role-item"
                                    onClick={() => {
                                        setQuery(role)
                                        setSelectedRole(role)
                                    }}
                                >
                                    {role}
                                </div>
                            ))}
                        </div>
                    )}

                    <div className="upload-file-row">
                        <input
                            id="file-upload"
                            type="file"
                            hidden
                            onChange={e => setFile(e.target.files[0])}
                        />
                        <label htmlFor="file-upload">
                            CHOOSE FILE
                        </label>
                        <span className="file-name">
                            {file ? file.name : "No file chosen"}
                        </span>
                    </div>

                    <div className="upload-action">
                        <button type="submit" disabled={!file || !selectedRole}>
                            INITIATE SCAN
                        </button>
                    </div>
                </form>
            </div>
        </>
    )
}

export default Upload