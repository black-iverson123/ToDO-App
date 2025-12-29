from fastapi import APIRouter, HTTPException, Depends
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from models.users import User
#import fake.users as service
import service.users as service
from errors import Duplicate, Missing
from datetime import datetime, timedelta

ACCESS_TOKEN_EXPIRE_MINUTES = 30

router  = APIRouter(prefix="/user")

#This makes a post to "/user/token" from form and returns an access token
oauth2_dep = OAuth2PasswordBearer(tokenUrl='/user/token')

def unauthed():
    raise HTTPException(
        status_code=401, detail="Incorrect username or passwor",
        headers={"WWW-Authenticate": "Bearer"}
    )

def get_current_user_dep(token: str = Depends(oauth2_dep)) -> User:
    user = service.get_current_user(token)
    if not user:
        unauthed()
    return user



# This endpoint is directed to by any call that has the oauth2_dep() dependency
@router.post('/token')
async def create_access_token(form_data: OAuth2PasswordRequestForm = Depends()):
    """Retrieve username and password from OAuth form and return access token"""
    user = service.auth_user(form_data.username, form_data.password)
    if not user:
        unauthed()
    expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = service.create_access_token(
        data={"sub": user.username}, expires=expires
    )
    return {"access_token": access_token, "token_type": "bearer"}

@router.get('/token')
def get_access_token(token: str = Depends(oauth2_dep)) -> dict:
    return {"token": token}

@router.post('/')
def create_user(user: User) -> User | None:
    try:
        return service.create_user(user)
    except Duplicate as exc:
        raise HTTPException(status_code=500, detail=exc.msg)

@router.patch('/')
def update_user(user: User, current_user: User = Depends(get_current_user_dep)) -> User | None:
    try:
        return service.update_user(user, current_user.id)
    except Missing as exc:
        raise HTTPException(status_code=404, detail=exc.msg)
    except Duplicate as exc:
        raise HTTPException(status_code=500, detail=exc.msg)

"""
@router.delete('/')
def remove_user(user_id: int):
    return service.remove_user(user_id)
"""