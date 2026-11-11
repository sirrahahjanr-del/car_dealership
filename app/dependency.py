from fastapi.security import OAuth2PasswordBearer
from fastapi import Depends,HTTPException

from app.database import local_session
from app.secruity import decode_token
from app.dao import user
token = OAuth2PasswordBearer(tokenUrl="/auth/login")

async def get_db():
    async with local_session() as session:
        yield session



def get_current_user(token = Depends(token)):

    data = decode_token(token)

    id = int(data.get("sub"))
    if id is None:
        raise HTTPException(404,detail="User not found")
    if user.get_by_id(get_db,id) is None:
         raise HTTPException(404,detail="User not found")
    return id
