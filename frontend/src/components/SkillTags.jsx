function SkillTags({ skills }) {
    return (
        <div className="tags">
            {skills.map(s => (
                <div
                    key={s.skill}
                    className={`tag ${
                        s.importance > 0.66
                            ? "high"
                            : s.importance > 0.33
                            ? "medium"
                            : "low"
                    }`}
                >
                    {s.skill}
                </div>
            ))}
        </div>
    )
}

export default SkillTags
