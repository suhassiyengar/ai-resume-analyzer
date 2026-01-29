import { useEffect, useState } from "react"
import { useNavigate } from "react-router-dom"

function Home({ dark, toggleDark }) {
    const [swapHero, setSwapHero] = useState(false)
    const navigate = useNavigate()

    useEffect(() => {
        const onScroll = () => {
            setSwapHero(window.scrollY > 140)
        }
        window.addEventListener("scroll", onScroll)
        return () => window.removeEventListener("scroll", onScroll)
    }, [])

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

                    <button
                        className="nav-btn primary"
                        onClick={() => navigate("/upload")}
                    >
                        INITIATE SCAN
                    </button>
                </div>
            </div>

            <div className="hero-wrapper">
                <div className={`hero ${swapHero ? "hidden" : ""}`}>
                    <h1 style={{ fontSize: "72px", marginBottom: "16px" }}>
                        AIRA
                    </h1>

                    <p style={{ color: "#9ca3af", maxWidth: "520px" }}>
                        Quietly analyzing resumes. Making potential visible.
                    </p>
                </div>

                <div className={`hero-action ${swapHero ? "visible" : ""}`}>
                    <button
                        className="nav-btn primary"
                        onClick={() => navigate("/upload")}
                    >
                        INITIATE SCAN
                    </button>
                </div>
            </div>

            <div className="about-section">
                <div className="card-container">
                    <div className="info-card">
                        <h3>About Aira</h3>
                        <p>
                            Aira is an intelligent resume analysis engine designed to bridge the gap between 
                            talent and opportunity. Using advanced pattern recognition, it scans resumes against 
                            specific job roles to provide instant, actionable feedback.
                        </p>
                        <p>
                            It eliminates the guesswork of applicant tracking systems, helping you understand 
                            exactly how your profile is perceived by algorithms.
                        </p>
                    </div>

                    <div className="info-card">
                        <h3>The Developer</h3>
                        <p className="highlight">Suhas Sreenath Iyengar</p>
                        <p>
                            Computer Science (AIML) undergraduate at PES University with a passion for 
                            systems-oriented problem solving and automation.
                        </p>
                        <p>
                            With a strong foundation in Python, Full-Stack development, and Networking protocols 
                            (creator of WHISPR & MAET), I build software that is scalable, reliable, and performance-focused.
                        </p>
                    </div>
                </div>
            </div>

            <div className="spacer"></div>
        </>
    )
}

export default Home