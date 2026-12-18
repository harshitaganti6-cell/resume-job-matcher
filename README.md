# 🧭 Resume–Job Matcher

![CI](https://github.com/harshitaganti6-cell/resume-job-matcher/actions/workflows/ci.yml/badge.svg)
![Python](https://img.shields.io/badge/python-3.10%2B-blue)
![Streamlit](https://img.shields.io/badge/demo-Streamlit-red)

Scores how well a resume fits a job description, lists the **required and nice-to-have skills you're missing**, and gives concrete suggestions to close the gap. Works with PDF, Word and text resumes, and runs fully locally, so no personal data leaves your machine.

> Built to answer a practical question during my own job search: *which roles should I apply to first, and what should I add to my resume for each one?*

![App screenshot](docs/app_screenshot.png)

## Example

```
$ python cli.py samples/resume_sample.txt samples/jd_*.txt

jd_ml_engineer: 67/100 — Good match
  required covered : 89%  APIs, Docker, Git, Machine Learning, NLP, Python, SQL, XGBoost, scikit-learn
  missing required : Model Evaluation
  missing preferred: AWS or Azure, Kubernetes, MLOps

jd_data_analyst: 63/100 — Good match
  ...

jd_genai_engineer: 35/100 — Partial match
  required covered : 29%  APIs, Python
  missing required : AWS or GCP, LLMs, LangChain, RAG, Transformers
  • Biggest gaps are in: MLOps & Cloud, NLP & GenAI.
```

## How it works

1. **Skill extraction:** a taxonomy of ~60 skills in 8 areas, each with aliases (`sklearn` → scikit-learn, `k8s` → Kubernetes, `keras` → TensorFlow). Word-boundary regexes avoid false hits such as "ml" inside "html".
2. **Requirement parsing:** the job post is split into *required* and *nice-to-have* sections from its headings ("Requirements", "Nice to have", "Bonus"…). Alternatives like **"AWS or GCP"** become one requirement that either skill satisfies, so candidates aren't penalised twice.
3. **Scoring (0–100):**

   | Component | Weight |
   |---|---|
   | Required-skill coverage | 60% |
   | Nice-to-have coverage | 15% |
   | Text similarity (TF cosine, bigrams) | 25% |

4. **Suggestions:** missing skills are grouped by area, with advice on how to show them (project bullets with measurable results).

The weights are deliberately simple and transparent. A recruiter or candidate can see exactly why a score is what it is.

## Quick start

```bash
git clone https://github.com/harshitaganti6-cell/resume-job-matcher.git
cd resume-job-matcher
pip install -r requirements.txt

streamlit run app.py                                         # interactive app
python cli.py my_resume.pdf job1.txt job2.txt                # rank several jobs at once
pytest -q                                                    # tests
```

## Project structure

```
├── app.py               # Streamlit app (upload resume, paste JD)
├── cli.py               # rank one resume against many job posts
├── matcher/
│   ├── skills.py        # skill taxonomy + aliases
│   ├── core.py          # extraction, requirement parsing, scoring
│   └── io.py            # PDF / DOCX / TXT reading
├── samples/             # fictional resume + 3 job descriptions
└── tests/               # pytest suite (runs in GitHub Actions)
```

## Limitations and next steps

- The taxonomy is focused on data/AI roles; extend `matcher/skills.py` for other fields.
- Keyword matching can't judge *depth* of a skill. Next step: semantic matching with sentence embeddings (e.g. `all-MiniLM-L6-v2`) to catch paraphrases such as "built forecasting models" → Time Series.
- Add an LLM-generated rewrite of resume bullets tailored to a specific job post.

## Author

**Harshita Ganti** — M.Tech in Artificial Intelligence
