from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from .database import get_db
from .models import User
from .security import read_token
bearer = HTTPBearer(auto_error=False)
def current_user(creds: HTTPAuthorizationCredentials = Depends(bearer), db: Session = Depends(get_db)):
    if not creds: raise HTTPException(401, "Please log in.")
    uid = read_token(creds.credentials)
    user = db.query(User).filter(User.id == uid).first() if uid else None
    if not user: raise HTTPException(401, "Session invalid or expired.")
    return user
