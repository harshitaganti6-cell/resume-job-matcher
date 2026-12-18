"""Core matching logic: skill extraction, requirement parsing and scoring."""
from __future__ import annotations

import re
from dataclasses import dataclass, field

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from matcher.skills import ALIASES, SKILL_GROUP

# Weights of the three score components (sum to 1)
W_REQUIRED, W_PREFERRED, W_TEXT = 0.60, 0.15, 0.25

_PATTERNS = {
    skill: re.compile(r"(?<![\w+#])(?:" + "|".join(a if a.startswith("\\b") else a for a in aliases) + r")(?![\w+#])",
                      re.IGNORECASE if skill != "R" else 0)
    for skill, aliases in ALIASES.items()
}
_PREFERRED_HEADER = re.compile(r"(preferred|nice[- ]to[- ]have|bonus|good to have|plus|desirable)", re.IGNORECASE)
_REQUIRED_HEADER = re.compile(r"(required|requirements|must[- ]have|qualifications|you have|what you.ll need)", re.IGNORECASE)
_YEARS = re.compile(r"(\d+)\s*\+?\s*(?:-\s*\d+\s*)?years?", re.IGNORECASE)


def extract_skills(text: str) -> set[str]:
    """Return canonical skill names mentioned in the text."""
    return {skill for skill, pattern in _PATTERNS.items() if pattern.search(text)}


Group = frozenset  # a requirement satisfied by ANY skill in the group ("AWS or GCP")
_ALTERNATIVE = re.compile(r"\bor\b|/|\beither\b", re.IGNORECASE)


_CLAUSE_SPLIT = re.compile(r"[,;:()]|\band\b|&", re.IGNORECASE)


def _line_groups(line: str) -> list[frozenset[str]]:
    """Split a line into clauses; skills joined by 'or' / '/' inside one clause form a group."""
    groups = []
    for clause in _CLAUSE_SPLIT.split(line):
        skills = extract_skills(clause)
        if len(skills) > 1 and _ALTERNATIVE.search(clause):
            groups.append(frozenset(skills))
        else:
            groups.extend(frozenset({s}) for s in skills)
    # Skills whose alias spans a separator (e.g. "Power BI") are caught on the whole line
    covered = set().union(*groups) if groups else set()
    groups.extend(frozenset({s}) for s in extract_skills(line) - covered)
    return groups


def split_requirements(job_text: str) -> tuple[list[frozenset[str]], list[frozenset[str]]]:
    """Split a job description into required and preferred requirement groups.

    Each group is a set of interchangeable skills: "AWS or GCP" is one group
    that is satisfied by either. Lines under a 'preferred / nice to have /
    bonus' heading, or lines that say so themselves, count as preferred.
    """
    required: list[frozenset[str]] = []
    preferred: list[frozenset[str]] = []
    section = "required"
    for line in job_text.splitlines():
        stripped = line.strip()
        is_heading = stripped.endswith(":") or (len(stripped) < 40 and not stripped.startswith(("-", "*", "•")))
        if is_heading and _PREFERRED_HEADER.search(stripped):
            section = "preferred"
        elif is_heading and _REQUIRED_HEADER.search(stripped):
            section = "required"
        target = preferred if (section == "preferred" or _PREFERRED_HEADER.search(stripped)) else required
        for group in _line_groups(stripped):
            if group not in required and group not in preferred:
                target.append(group)
    return required, preferred


def years_required(job_text: str) -> int | None:
    matches = [int(m) for m in _YEARS.findall(job_text) if int(m) < 30]
    return min(matches) if matches else None


def text_similarity(a: str, b: str) -> float:
    # Plain term-frequency cosine: IDF fitted on only two documents would penalise shared terms
    vec = TfidfVectorizer(stop_words="english", ngram_range=(1, 2), sublinear_tf=True, use_idf=False)
    tfidf = vec.fit_transform([a, b])
    return float(cosine_similarity(tfidf[0], tfidf[1])[0, 0])


@dataclass
class MatchReport:
    score: float
    required_coverage: float
    preferred_coverage: float
    text_similarity: float
    matched_required: list[str]
    missing_required: list[str]
    matched_preferred: list[str]
    missing_preferred: list[str]
    extra_skills: list[str]
    years_required: int | None
    suggestions: list[str] = field(default_factory=list)

    @property
    def verdict(self) -> str:
        if self.score >= 75:
            return "Strong match"
        if self.score >= 55:
            return "Good match"
        if self.score >= 35:
            return "Partial match"
        return "Weak match"


def _coverage(have: set[str], groups: list[frozenset[str]]) -> float:
    return sum(bool(have & g) for g in groups) / len(groups) if groups else 1.0


def _label(group: frozenset[str]) -> str:
    return " or ".join(sorted(group))


def _suggest(missing_required: list[str], missing_preferred: list[str], sim: float) -> list[str]:
    tips = []
    if missing_required:
        tips.append(f"Add evidence of {', '.join(missing_required[:4])} — a project bullet with a measurable result "
                    "is stronger than a skills-list entry.")
    groups = sorted({SKILL_GROUP[s] for label in missing_required for s in label.split(" or ")})
    if groups:
        tips.append(f"Biggest gaps are in: {', '.join(groups)}.")
    if missing_preferred:
        tips.append(f"Nice-to-haves you could mention if you have them: {', '.join(missing_preferred[:4])}.")
    if sim < 0.20:
        tips.append("Your wording differs a lot from the job post. Mirror its key phrases where they truthfully apply.")
    if not tips:
        tips.append("Your resume covers this role well. Tailor the summary line to the job title.")
    return tips


def match(resume_text: str, job_text: str) -> MatchReport:
    resume_skills = extract_skills(resume_text)
    required, preferred = split_requirements(job_text)

    req_cov = _coverage(resume_skills, required)
    pref_cov = _coverage(resume_skills, preferred)
    sim = text_similarity(resume_text, job_text)
    sim_scaled = min(sim / 0.5, 1.0)  # TF cosine between a resume and a job post rarely exceeds ~0.5
    score = 100 * (W_REQUIRED * req_cov + W_PREFERRED * pref_cov + W_TEXT * sim_scaled)

    all_required = set().union(*required) if required else set()
    all_preferred = set().union(*preferred) if preferred else set()
    missing_req = sorted(_label(g) for g in required if not resume_skills & g)
    missing_pref = sorted(_label(g) for g in preferred if not resume_skills & g)
    return MatchReport(
        score=round(score, 1),
        required_coverage=round(req_cov, 3),
        preferred_coverage=round(pref_cov, 3),
        text_similarity=round(sim, 3),
        matched_required=sorted(all_required & resume_skills),
        missing_required=missing_req,
        matched_preferred=sorted((all_preferred - all_required) & resume_skills),
        missing_preferred=missing_pref,
        extra_skills=sorted(resume_skills - all_required - all_preferred),
        years_required=years_required(job_text),
        suggestions=_suggest(missing_req, missing_pref, sim),
    )
