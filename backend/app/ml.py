
import re
from pathlib import Path

import pandas as pd
import joblib

from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression


ROOT = Path(__file__).resolve().parents[1]
MODEL_FILE = ROOT / "data" / "model.joblib"
DEMO = ROOT / "data" / "demo_jobs.csv"

ROWS = [
    ("Junior data analyst. Basic SQL and Excel. Two interview rounds.", 0),
    ("Software intern. Learn Python with a mentor. Submit resume.", 0),
    ("Customer support role. Clear salary and formal interview.", 0),
    ("Marketing assistant. Responsibilities are clearly listed.", 0),
    ("Guaranteed job selection. Pay refundable registration fee immediately.", 1),
    ("Send OTP and bank details for salary activation.", 1),
    ("Urgent hiring. Pay a security deposit before joining.", 1),
    ("No interview required. Very high salary. Send payment.", 1),
    ("Get rich fast. Registration fee required before company is revealed.", 1),
    ("Selected instantly. Share bank details and identity documents.", 1)
]


def model_load():
    if MODEL_FILE.exists():
        try:
            return joblib.load(MODEL_FILE), "Trained model file"
        except Exception:
            pass

    DEMO.parent.mkdir(exist_ok=True)

    if not DEMO.exists():
        pd.DataFrame(
            ROWS, columns=["text", "fraudulent"]
        ).to_csv(DEMO, index=False)

    df = pd.read_csv(DEMO).fillna("")

    pipe = Pipeline([
        ("tfidf", TfidfVectorizer(
            ngram_range=(1, 2),
            stop_words="english",
            max_features=12000
        )),
        ("lr", LogisticRegression(
            max_iter=1000,
            class_weight="balanced"
        ))
    ])

    pipe.fit(
        df["text"].astype(str),
        df["fraudulent"].astype(int)
    )

    return pipe, "Small synthetic demonstration dataset"


MODEL, SOURCE = model_load()


RULES = {
    "Upfront payment request": [
        r"registration fee", r"upfront fee",
        r"security deposit", r"processing charge",
        r"pay money", r"pay a fee"
    ],
    "Guaranteed job selection": [
        r"guaranteed job", r"guaranteed selection",
        r"guaranteed placement", r"selected instantly"
    ],
    "No interview process": [
        r"no interview", r"without interview",
        r"interview not required"
    ],
    "Bank details or OTP request": [
        r"bank account details", r"\botp\b",
        r"salary activation"
    ],
    "Sensitive identity information": [
        r"passport scan", r"identity documents",
        r"aadhaar"
    ],
    "Unrealistic income promise": [
        r"huge income", r"get rich fast",
        r"very high salary"
    ],
    "Urgent pressure tactics": [
        r"immediately", r"today only",
        r"urgent hiring"
    ]
}


def analyze(text):

    # Input validation
    if not isinstance(text, str):
        raise ValueError("Job description must be text.")

    text = re.sub(r"\s+", " ", text).strip()

    if not text:
        raise ValueError("Job description cannot be empty.")

    if len(text) < 20:
        raise ValueError(
            "Please enter a more detailed job description (at least 20 characters)."
        )

    if len(text) > 10000:
        raise ValueError(
            "Job description is too long. Maximum length is 10,000 characters."
        )

    # ML prediction
    probabilities = MODEL.predict_proba([text])[0]

    fraud_probability = float(probabilities[1])
    genuine_probability = float(probabilities[0])

    # Suspicious indicator detection
    flags = []

    for name, patterns in RULES.items():
        if any(re.search(pattern, text, re.I) for pattern in patterns):
            flags.append(name)

    # Risk score
    rule_risk = min(len(flags) * 0.18, 0.95)
    risk_score = max(fraud_probability, rule_risk)

    # Final classification
    is_suspicious = fraud_probability >= 0.5 or len(flags) >= 2

    if is_suspicious:
        prediction = "Potentially Fraudulent"
    else:
        prediction = "Likely Genuine"

    # Risk level
    if risk_score >= 0.75:
        risk_level = "Critical"
    elif risk_score >= 0.50:
        risk_level = "High"
    elif risk_score >= 0.25:
        risk_level = "Medium"
    else:
        risk_level = "Low"

    # Confidence score
    confidence = max(
        fraud_probability,
        genuine_probability
    ) * 100

    # Explainable result
    if flags:
        explanation = (
            "The following suspicious patterns were detected: "
            + ", ".join(flags)
        )
    else:
        explanation = (
            "No common suspicious phrases were detected. "
            "However, this does not guarantee that the job is genuine."
        )

    return {
        "prediction": prediction,
        "fraud_probability": round(fraud_probability, 4),
        "genuine_probability": round(genuine_probability, 4),
        "risk_score": round(float(risk_score), 4),
        "risk_level": risk_level,
        "confidence": round(confidence, 2),
        "indicators": flags,
        "model_source": SOURCE,
        "explanation": explanation,
        "recommendations": [
            "Never pay fees to secure a job or interview.",
            "Verify the vacancy on the company's official website.",
            "Check the recruiter's email domain.",
            "Never share OTPs, passwords or banking credentials."
        ],
        "disclaimer": (
            "This is an automated screening result, not a guarantee "
            "or legal finding. Always verify independently."
        )
    }
