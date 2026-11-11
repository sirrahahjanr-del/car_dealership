from fastapi import APIRouter,Depends,Request
from fastapi.security import OAuth2PasswordRequestForm
from app.schema import UserResponse,UserCreate
from app.dependency import get_db
from app.secruity import hash_password,verify_password,create_access_token,create_refresh_token
from app.ratelimiting import limiter
from fastapi import HTTPException

from app.dao import auth
auth_router = APIRouter(prefix="/auth", tags=["Auth"])


@auth_router.post("/register" , response_model=UserResponse)
@limiter.limit("5/minute")
async def register(request:Request,data:UserCreate,db = Depends(get_db)):
    result = await auth.get_by_email(db,data.email)
    if result is not None:
        raise HTTPException(400,detail="Already register with this email")

    data.password = hash_password(data.password)
    user = await auth.create_user(db,data)
    return user


@auth_router.post("/login")
@limiter.limit("5/minute")
async def login(request:Request,data:OAuth2PasswordRequestForm = Depends(),db = Depends(get_db)):
    result = await auth.get_by_email(db,data.username)
    if result is None or not verify_password(data.password,result.hash_password):
        raise HTTPException(401,detail="Incoorrect email or password")

    token_access = create_refresh_token(result.id)
    token_refresh = create_refresh_token(result.id)

    return {
        "access_token": token_access,
        "token_refresh" : token_refresh
    }



    



    