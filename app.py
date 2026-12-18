"""Streamlit demo: upload a resume, paste a job description, see the fit.

Run:  streamlit run app.py
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd
import streamlit as st

from matcher import match
from matcher.io import read_text
from matcher.skills import SKILL_GROUP

SAMPLES = Path(__file__).parent / "samples"
st.set_page_config(page_title="Resume–Job Matcher", page_icon="🧭", layout="wide")

st.title("🧭 Resume–Job Matcher")
st.caption("Scores how well a resume fits a job post, shows the missing skills and suggests what to improve. "
           "Everything runs locally; nothing is uploaded anywhere.")

left, right = st.columns(2)
with left:
    st.subheader("Resume")
    upload = st.file_uploader("Upload PDF, DOCX or TXT", type=["pdf", "docx", "txt"])
    default_resume = (SAMPLES / "resume_sample.txt").read_text()
    resume_text = read_text(upload.getvalue(), upload.name) if upload else default_resume
    resume_text = st.text_area("Resume text", resume_text, height=300)

with right:
    st.subheader("Job description")
    jd_files = sorted(SAMPLES.glob("jd_*.txt"))
    pick = st.selectbox("Sample job post", [f.stem.removeprefix("jd_").replace("_", " ").title() for f in jd_files])
    jd_default = jd_files[[f.stem.removeprefix("jd_").replace("_", " ").title() for f in jd_files].index(pick)].read_text()
    job_text = st.text_area("Paste a job description", jd_default, height=300)

if resume_text.strip() and job_text.strip():
    r = match(resume_text, job_text)
    st.divider()

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Match score", f"{r.score:.0f}/100", r.verdict, delta_color="off")
    c2.metric("Required skills covered", f"{r.required_coverage:.0%}")
    c3.metric("Nice-to-haves covered", f"{r.preferred_coverage:.0%}")
    c4.metric("Experience asked", f"{r.years_required}+ yrs" if r.years_required else "Not stated")
    st.progress(min(r.score / 100, 1.0))

    a, b = st.columns(2)
    with a:
        st.markdown("#### ✅ You have")
        st.markdown(" ".join(f"`{s}`" for s in r.matched_required + r.matched_preferred) or "_none_")
        if r.extra_skills:
            st.markdown("**Other skills on your resume:** " + ", ".join(r.extra_skills))
    with b:
        st.markdown("#### ❌ Missing")
        st.markdown("**Required:** " + (" ".join(f"`{s}`" for s in r.missing_required) or "_none 🎉_"))
        st.markdown("**Nice to have:** " + (" ".join(f"`{s}`" for s in r.missing_preferred) or "_none_"))

    st.markdown("#### 💡 Suggestions")
    for tip in r.suggestions:
        st.markdown(f"- {tip}")

    with st.expander("How the score is calculated"):
        st.markdown(
            "- **60%** required-skill coverage (\"AWS or GCP\" counts as one requirement)\n"
            "- **15%** nice-to-have coverage\n"
            "- **25%** overall text similarity between resume and job post\n\n"
            f"Raw text similarity: `{r.text_similarity}`"
        )
        gaps = pd.Series([SKILL_GROUP[s] for label in r.missing_required for s in label.split(" or ")])
        if not gaps.empty:
            st.bar_chart(gaps.value_counts(), horizontal=True)
