from fastapi import Depends,APIRouter,HTTPException

from app.schema import VechileResponse,VechileCreate
from app.dependency import get_current_user,get_db
from app.dao import vehicle
from app.caching import vehicle_cache
vechile_router = APIRouter(prefix="/vechiles" , tags=["Vechile"])



@vechile_router.get("/",response_model=list[VechileResponse])
async def vechiles(db = Depends(get_db),id = Depends(get_current_user)):
    key = f"user_{id}"
    if key in vehicle_cache:
        return vehicle_cache[key]
    data = await vehicle.get_all(db,id)
    vehicle_cache[key] = data
    return data

@vechile_router.get("/{id}",response_model= VechileResponse)
async def vechile(id:int,db = Depends(get_db),user_id = Depends(get_current_user)):
    data = await vehicle.get_single(db,id,user_id)
    if data is None:
        raise HTTPException(404,detail="Not found")
    key = f"user_{id}"
    vehicle_cache.pop(key,None)
    return data


@vechile_router.post("",response_model=VechileResponse)
async def buy(data:VechileCreate,db = Depends(get_db),user_id = Depends(get_current_user)):
    data = await vehicle.create(db,data,user_id)
    key = f"user_{id}"
    vehicle_cache.pop(key,None)
    return data

@vechile_router.put("/{id}",response_model=VechileResponse)
async def update(id:int,data:VechileCreate,db = Depends(get_db),user_id = Depends(get_current_user)):
    vehicle_data = await vehicle.get_by_id(db,id,user_id)
    if vehicle_data is None:
        raise HTTPException(404,detail="Not found")
    
    result = await vehicle.update(db,vehicle_data,data)
    key = f"user_{id}"
    vehicle_cache.pop(key,None)
    return result





@vechile_router.delete("/{id}",)
async def update(id:int,db = Depends(get_db),user_id = Depends(get_current_user)):
    vechile_data = await vehicle.get_by_id(db,id,user_id)
    if vechile_data is None:
        raise HTTPException(404,detail="Not found")

    await vehicle.deleted(db,vechile_data)
    key = f"user_{id}"
    vehicle_cache.pop(key,None)
    return {"message" : " Deleted Successfully"}
