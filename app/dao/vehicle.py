from sqlalchemy.ext.asyncio import AsyncSession

from sqlalchemy import select

from app.models import Vehcile


async def get_all(db:AsyncSession,id):
    data = await db.execute(select(Vehcile).where(Vehcile.owner_id == id))
    return data.scalars().all()



async def get_single(db:AsyncSession,id,user_id):
    data = await db.execute(select(Vehcile).where(Vehcile.owner_id == user_id, Vehcile.id ==id))
    return data.scalar_one_or_none()


async def create(db:AsyncSession,data,user_id):
    new_data = Vehcile(company_name = data.company_name,model = data.model,owner_id = user_id)
    db.add(new_data)
    await db.commit()
    await db.refresh(new_data)
    return new_data
    

async def get_by_id(db:AsyncSession,id,user_id):
    data = await db.execute(select(Vehcile).where(Vehcile.id == id,Vehcile.owner_id == user_id))
    return data.scalar_one_or_none()


async def update(db:AsyncSession,vehcile,data):
    vehcile.company_name = data.company_name
    vehcile.model = data.model
    await db.commit()
    await db.refresh(vehcile)
    return vehcile

async def deleted(db:AsyncSession,data):
    await db.delete(data)
    await db.commit()
    