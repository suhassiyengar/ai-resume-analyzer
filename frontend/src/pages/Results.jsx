import { useLocation, useNavigate } from "react-router-dom"
import "../styles/layout.css" // Ensure this imports your main CSS

function Results({ dark, toggleDark }) {
    const { state } = useLocation()
    const navigate = useNavigate()

    if (!state) {
        return (
            <div className={`results-page ${!dark ? "light-mode" : ""}`}>
                <div className="error-container">
                    <h2>No results found</h2>
                    <button className="scan-again-btn" onClick={() => navigate("/upload")}>
                        Go Back
                    </button>
                </div>
            </div>
        )
    }

    const missingSkills = Array.isArray(state.missing_skills)
        ? state.missing_skills
        : []

    return (
        <div className={`results-page ${!dark ? "light-mode" : ""}`}>
            
            {/* Navbar */}
            <div className="navbar" style={{ position: "fixed", background: dark ? "rgba(0,0,0,0.8)" : "rgba(255,255,255,0.9)" }}>
                <div 
                    className="nav-left" 
                    onClick={() => navigate("/")}
                    style={{ cursor: "pointer", color: dark ? "#fff" : "#000" }}
                >
                    Aira
                </div>
                <div className="nav-right">
                    <button className="nav-btn" onClick={toggleDark}>
                        MODE: {dark ? "DARK" : "LIGHT"}
                    </button>
                </div>
            </div>

            {/* Content */}
            <div className="results-content">
                
                {/* Card 1: Predicted Role */}
                <div className="result-card">
                    <h1 className="card-title">Predicted Role</h1>
                    <p className="card-value">{state.predicted_role}</p>
                </div>

                {/* Card 2: Match Percentage */}
                <div className="result-card">
                    <h1 className="card-title">Match Percentage</h1>
                    <p className="card-value">{state.match_percentage}%</p>
                </div>

                {/* Card 3: Missing Skills (Model Confidence Removed) */}
                <div className="result-card">
                    <h1 className="card-title">Missing Skills</h1>
                    {missingSkills.length === 0 ? (
                        <p className="card-value">No critical gaps 🎉</p>
                    ) : (
                        <ul className="skills-list">
                            {missingSkills.map((item, i) => {
                                const label = typeof item === "string" ? item : item.skill
                                return <li key={i}>{label}</li>
                            })}
                        </ul>
                    )}
                </div>

                {/* Action Button */}
                <div className="action-wrapper">
                    <button
                        className="scan-again-btn"
                        onClick={() => navigate("/upload")}
                    >
                        INITIATE ANOTHER SCAN
                    </button>
                </div>

            </div>
        </div>
    )
}

export default Results