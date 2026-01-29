function ProgressCircle({ value }) {
    const deg = value * 3.6
    return (
        <div
            style={{
                width: 140,
                height: 140,
                borderRadius: "50%",
                background: `conic-gradient(var(--accent) ${deg}deg, #ddd 0deg)`,
                display: "flex",
                alignItems: "center",
                justifyContent: "center",
                fontSize: 26,
                fontWeight: "bold"
            }}
        >
            {value}%
        </div>
    )
}

export default ProgressCircle
