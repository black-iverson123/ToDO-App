from models.users import User
import data.users as data
from jose import jwt
from passlib.context import CryptContext
from datetime import datetime, timedelta
import os

SECRET_KEY = "keep_me_safe"
ALGORITHM = "HS256"
pwd_context = CryptContext(schemes=['bcrypt'], deprecated="auto")


def verify_password(password: str, hash_password:str) -> bool:
    """ password is hashed and compared with hashed one in database"""
    return pwd_context.verify(password, hash_password)

def get_hash(password) -> str:
    """Returns the hashed version of plain password"""
    return pwd_context.hash(password)


def get_jwt_username(token: str) -> str | None:
    """Return username from JWT access"""
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        if not (username := payload.get('sub')):
            return None
    except jwt.JWTError:
        return None
    return username

def get_current_user(token: str) -> User | None:
    """Decode an OAuth access token and return the user"""
    if not (username := get_jwt_username(token)):
        return None

    if (user := lookup_user(username)):
        return user
    return None


def lookup_user(username: str) -> User | None:
    """Return a matching User from database for name"""
    if (user := data.get_by_username(username)):
        return user
    return None

def auth_user(username: str, password: str) -> User | None:
    """Aunthenticate username and password"""
    if not (user := lookup_user(username)):
        return None
    if not verify_password(password, user.password):
        return None
    return user

def create_access_token(data: dict, expires: timedelta | None = None):
    """Return a JWT access token"""

    src = data.copy()
    now = datetime.utcnow()
    if not expires:
        expires = timedelta(minutes=15)
    src.update({"exp": now + expires})
    encoded_jwt = jwt.encode(src, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt



# CRUD calls --------------------------------------------------------------

def create_user(user: User) -> User | None:
    user.password = get_hash(user.password)
    return data.create_user(user)

def update_user(user:User, user_id: int) -> User | None:
    if user.password:
        user.password = get_hash(user.password)
    return data.update_user(user, user_id)

def remove_user(user_id: int) -> bool | None:
    return data.remove_user(user_id)