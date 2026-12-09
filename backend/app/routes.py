
import json

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import desc

from .database import get_db
from .models import User, Analysis
from .schemas import RegisterIn, LoginIn, JobIn, ProfileIn, PasswordIn
from .security import hash_password, verify_password, make_token
from .auth import current_user
from .ml import analyze


router = APIRouter()


def user_data(u):
    return {
        "id": u.id,
        "full_name": u.full_name,
        "email": u.email,
        "created_at": u.created_at.isoformat()
    }


def get_indicators(a):
    try:
        return json.loads(a.indicators_json or "[]")
    except (json.JSONDecodeError, TypeError):
        return []


def serialize(a):
    probability = float(a.fraud_probability or 0)
    indicators = get_indicators(a)

    risk_score = max(
        probability,
        min(0.95, len(indicators) * 0.18)
    )

    if risk_score >= 0.75:
        risk_level = "Critical"
    elif risk_score >= 0.50:
        risk_level = "High"
    elif risk_score >= 0.25:
        risk_level = "Medium"
    else:
        risk_level = "Low"

    return {
        "id": a.id,
        "job_title": a.job_title,
        "company_name": a.company_name,
        "description": a.description,
        "prediction": a.prediction,
        "fraud_probability": round(probability, 4),
        "genuine_probability": round(1 - probability, 4),
        "risk_score": round(risk_score, 4),
        "risk_level": risk_level,
        "confidence": round(max(probability, 1 - probability) * 100, 2),
        "indicators": indicators,
        "created_at": a.created_at.isoformat()
    }


@router.post("/auth/register", status_code=201)
def register(p: RegisterIn, db: Session = Depends(get_db)):
    email = p.email.lower()

    if db.query(User).filter(User.email == email).first():
        raise HTTPException(409, "Email already registered.")

    u = User(
        full_name=p.full_name.strip(),
        email=email,
        password_hash=hash_password(p.password)
    )

    db.add(u)
    db.commit()
    db.refresh(u)

    return {
        "message": "Account created. Please log in.",
        "user": user_data(u)
    }


@router.post("/auth/login")
def login(p: LoginIn, db: Session = Depends(get_db)):
    u = db.query(User).filter(User.email == p.email.lower()).first()

    if not u or not verify_password(p.password, u.password_hash):
        raise HTTPException(401, "Invalid email or password.")

    return {
        "access_token": make_token(u.id),
        "token_type": "bearer",
        "user": user_data(u)
    }


@router.get("/auth/me")
def me(u: User = Depends(current_user)):
    return user_data(u)


@router.post("/auth/logout")
def logout(u: User = Depends(current_user)):
    return {
        "message": "Discard the access token on this device to log out."
    }


@router.post("/analyze")
def analyze_route(
    p: JobIn,
    db: Session = Depends(get_db),
    u: User = Depends(current_user)
):
    text = " ".join([
        p.job_title or "",
        p.company_name or "",
        p.job_description or "",
        p.salary_details or "",
        p.job_location or "",
        p.application_requirements or "",
        p.company_website or ""
    ])

    # Handle invalid job descriptions
    try:
        result = analyze(text)
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))

    a = Analysis(
        user_id=u.id,
        job_title=p.job_title,
        company_name=p.company_name,
        description=p.job_description,
        prediction=result["prediction"],
        fraud_probability=result["fraud_probability"],
        indicators_json=json.dumps(result["indicators"])
    )

    db.add(a)
    db.commit()
    db.refresh(a)

    result["id"] = a.id

    return result


@router.get("/history")
def history(
    search: str = "",
    filter: str = "",
    db: Session = Depends(get_db),
    u: User = Depends(current_user)
):
    q = db.query(Analysis).filter(Analysis.user_id == u.id)

    if search:
        like = f"%{search}%"
        q = q.filter(
            (Analysis.job_title.ilike(like)) |
            (Analysis.company_name.ilike(like))
        )

    if filter in ("Likely Genuine", "Potentially Fraudulent"):
        q = q.filter(Analysis.prediction == filter)

    return [
        serialize(a)
        for a in q.order_by(desc(Analysis.created_at)).all()
    ]


@router.get("/history/{aid}")
def detail(
    aid: int,
    db: Session = Depends(get_db),
    u: User = Depends(current_user)
):
    a = db.query(Analysis).filter(
        Analysis.id == aid,
        Analysis.user_id == u.id
    ).first()

    if not a:
        raise HTTPException(404, "Analysis not found.")

    return serialize(a)


@router.delete("/history/{aid}")
def delete(
    aid: int,
    db: Session = Depends(get_db),
    u: User = Depends(current_user)
):
    a = db.query(Analysis).filter(
        Analysis.id == aid,
        Analysis.user_id == u.id
    ).first()

    if not a:
        raise HTTPException(404, "Analysis not found.")

    db.delete(a)
    db.commit()

    return {"message": "Deleted."}


@router.get("/dashboard")
def dashboard(
    db: Session = Depends(get_db),
    u: User = Depends(current_user)
):
    rows = db.query(Analysis).filter(
        Analysis.user_id == u.id
    ).order_by(desc(Analysis.created_at)).all()

    return {
        "total": len(rows),
        "fraudulent": sum(
            x.prediction == "Potentially Fraudulent" for x in rows
        ),
        "genuine": sum(
            x.prediction == "Likely Genuine" for x in rows
        ),
        "recent": [serialize(x) for x in rows[:5]]
    }


@router.put("/profile")
def profile(
    p: ProfileIn,
    db: Session = Depends(get_db),
    u: User = Depends(current_user)
):
    u.full_name = p.full_name.strip()
    db.commit()
    db.refresh(u)

    return user_data(u)


@router.put("/profile/password")
def password(
    p: PasswordIn,
    db: Session = Depends(get_db),
    u: User = Depends(current_user)
):
    if not verify_password(p.current_password, u.password_hash):
        raise HTTPException(400, "Current password is incorrect.")

    u.password_hash = hash_password(p.new_password)
    db.commit()

    return {"message": "Password updated."}
