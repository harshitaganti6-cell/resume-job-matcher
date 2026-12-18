"""Skill taxonomy: canonical skill name -> aliases that may appear in text.

Grouped by area so the report can show where the gaps are. Extend freely.
"""

SKILLS: dict[str, dict[str, list[str]]] = {
    "Programming": {
        "Python": ["python"],
        "SQL": ["sql", "mysql", "postgresql", "postgres", "t-sql"],
        "R": [r"\bR\b"],
        "Java": ["java"],
        "C++": [r"c\+\+"],
        "JavaScript": ["javascript", "js", "typescript"],
        "Bash": ["bash", "shell scripting"],
    },
    "Machine Learning": {
        "Machine Learning": ["machine learning", "ml"],
        "Deep Learning": ["deep learning", "neural networks?"],
        "scikit-learn": ["scikit-learn", "sklearn"],
        "PyTorch": ["pytorch", "torch"],
        "TensorFlow": ["tensorflow", "keras"],
        "XGBoost": ["xgboost", "lightgbm", "gradient boosting"],
        "Feature Engineering": ["feature engineering"],
        "Model Evaluation": ["model evaluation", "cross[- ]validation", "a/b testing"],
        "Explainable AI": ["explainable ai", "xai", "shap", "lime", "interpretability"],
        "Time Series": ["time series", "forecasting"],
        "Anomaly Detection": ["anomaly detection", "outlier detection"],
    },
    "NLP & GenAI": {
        "NLP": ["nlp", "natural language processing", "text classification"],
        "Transformers": ["transformers?", "bert", "hugging ?face"],
        "LLMs": ["llms?", "large language models?", "gpt", "prompt engineering"],
        "RAG": ["rag", "retrieval[- ]augmented generation", "vector databases?", "embeddings"],
        "LangChain": ["langchain", "llamaindex"],
    },
    "Computer Vision": {
        "Computer Vision": ["computer vision", "image classification", "object detection"],
        "OpenCV": ["opencv"],
        "CNNs": ["cnns?", "convolutional neural networks?"],
    },
    "Data": {
        "Pandas": ["pandas"],
        "NumPy": ["numpy"],
        "Data Visualization": ["data visuali[sz]ation", "matplotlib", "seaborn", "plotly", "tableau", "power ?bi"],
        "Statistics": ["statistics", "statistical", "hypothesis testing"],
        "Spark": ["spark", "pyspark", "databricks"],
        "ETL": ["etl", "data pipelines?", "airflow"],
    },
    "MLOps & Cloud": {
        "Docker": ["docker", "containers?"],
        "Kubernetes": ["kubernetes", "k8s"],
        "AWS": ["aws", "sagemaker", "amazon web services"],
        "Azure": ["azure"],
        "GCP": ["gcp", "google cloud", "vertex ai"],
        "MLOps": ["mlops", "mlflow", "model deployment", "model monitoring"],
        "APIs": ["fastapi", "flask", "rest apis?"],
        "Git": ["git", "github", "gitlab"],
        "CI/CD": ["ci/cd", "github actions", "jenkins"],
    },
    "Soft Skills": {
        "Communication": ["communication", "stakeholders?", "presenting"],
        "Teamwork": ["teamwork", "collaborat\\w*", "cross-functional"],
        "Problem Solving": ["problem[- ]solving", "analytical"],
    },
}

# Flat lookups
SKILL_GROUP = {skill: group for group, skills in SKILLS.items() for skill in skills}
ALIASES = {skill: aliases for skills in SKILLS.values() for skill, aliases in skills.items()}
