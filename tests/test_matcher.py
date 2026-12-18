from pathlib import Path

from matcher import extract_skills, match
from matcher.core import split_requirements, years_required
from matcher.io import read_file

SAMPLES = Path(__file__).resolve().parent.parent / "samples"


def test_extracts_aliases():
    skills = extract_skills("Built models with sklearn and keras, deployed on k8s using GitHub Actions")
    assert {"scikit-learn", "TensorFlow", "Kubernetes", "CI/CD", "Git"} <= skills


def test_no_false_positives_inside_words():
    # "ml" inside "html", "rag" inside "storage", "r" inside words
    assert extract_skills("html storage report") == set()


def test_r_language_case_sensitive():
    assert "R" in extract_skills("Statistics in R and Python")
    assert "R" not in extract_skills("a r b")


def test_or_creates_one_requirement():
    required, _ = split_requirements("Requirements:\n- Cloud experience on AWS or GCP\n- Python and SQL")
    assert frozenset({"AWS", "GCP"}) in required
    assert frozenset({"Python"}) in required and frozenset({"SQL"}) in required


def test_preferred_section():
    required, preferred = split_requirements("Requirements:\n- Python\n\nNice to have:\n- Docker\n- Kubernetes")
    assert required == [frozenset({"Python"})]
    assert frozenset({"Docker"}) in preferred and frozenset({"Kubernetes"}) in preferred


def test_years():
    assert years_required("Need 3+ years of Python and 5 years overall") == 3
    assert years_required("No experience requirement") is None


def test_perfect_resume_scores_high():
    jd = "Requirements:\n- Python\n- SQL\n- Docker"
    assert match("Python developer, SQL expert, Docker deployments", jd).score > 80


def test_ranking_on_samples():
    resume = read_file(SAMPLES / "resume_sample.txt")
    ml = match(resume, read_file(SAMPLES / "jd_ml_engineer.txt"))
    genai = match(resume, read_file(SAMPLES / "jd_genai_engineer.txt"))
    assert ml.score > genai.score
    assert "RAG" in genai.missing_required


def test_score_bounds():
    r = match("", "Requirements:\n- Python")
    assert 0 <= r.score <= 100
    assert r.missing_required == ["Python"]
