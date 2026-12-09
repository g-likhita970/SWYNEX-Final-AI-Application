import os
from datetime import datetime, timedelta, timezone
from jose import jwt, JWTError
from passlib.context import CryptContext
SECRET = os.getenv("JWT_SECRET", "development-secret-change-before-deploy")
ALGORITHM = "HS256"
MINUTES = int(os.getenv("ACCESS_TOKEN_MINUTES", "120"))
pwd = CryptContext(schemes=["bcrypt"], deprecated="auto")
def hash_password(value): return pwd.hash(value)
def verify_password(value, hashed): return pwd.verify(value, hashed)
def make_token(user_id):
    exp = datetime.now(timezone.utc) + timedelta(minutes=MINUTES)
    return jwt.encode({"sub": str(user_id), "exp": exp}, SECRET, algorithm=ALGORITHM)
def read_token(token):
    try: return int(jwt.decode(token, SECRET, algorithms=[ALGORITHM]).get("sub"))
    except (JWTError, TypeError, ValueError): return None
