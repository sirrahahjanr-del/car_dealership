from fastapi import APIRouter,Depends

from app.dependency import get_db,get_current_user
from app.schema import UserResponse,UserUpdate
from app.dao import user
from app.caching import user_cache

user_router = APIRouter(prefix="/user",tags=["User"])





@user_router.get("/me",response_model=UserResponse)
async def get_me(db = Depends(get_db),id = Depends(get_current_user)):
    key = str(id)
    if key in user_cache:
        return user_cache[key]
    user_me = await user.get_by_id(db,id)
    user_cache[key] = user_me
    return user_me


@user_router.put("/me",response_model=UserResponse)
async def update_me(data:UserUpdate,db = Depends(get_db),id = Depends(get_current_user)):
    user_data = await user.get_by_id(db,id)
    updated_user = await user.update(db,user_data,data)
    key = str(id)
    user_cache.pop(key,None)
    return updated_user


@user_router.delete("/me")
async def delete_me(db = Depends(get_db),id = Depends(get_current_user)):
    user_data = await user.get_by_id(db,id)
    await user.deleted(db,user_data)
    key = str(id)
    user_cache.pop(key,None)
    return {"message": "User has been Deleted Successfully"}