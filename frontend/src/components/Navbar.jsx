import { useNavigate } from "react-router-dom"

function Navbar() {
    const navigate = useNavigate()

    return (
        <div className="navbar">
            <h2 className="brand" onClick={() => navigate("/")}>
                Aira
            </h2>

            <button className="mode-btn">MODE: DARK</button>
        </div>
    )
}

export default Navbar
