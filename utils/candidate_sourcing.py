import re


def source_candidates(resumes, skills=("Python", "Java"), min_experience=4, location="Remote"):
    """Return the people with any of the skills, enough years of experience and the right location."""
    # Whole words only, so that "Java" does not also match "JavaScript"
    wanted = "|".join(rf"(?<!\w){re.escape(skill)}(?![\w+#])" for skill in skills)
    candidates = resumes[
        (resumes["experience"] >= min_experience)
        & resumes["skills"].str.contains(wanted, case=False, na=False)
        & (resumes["location"].str.strip().str.lower() == location.lower())
    ]
    if candidates.empty:
        raise ValueError("No candidates match the given criteria.")
    return candidates
