
from app.models import User
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select





async def get_by_id(db:AsyncSession,id):
    data = await db.execute(select(User).where(User.id == id))
    return data.scalar_one_or_none()



async def update(db:AsyncSession,user_data,data):
    user_data.username = data.username
    user_data.email = data.email

    await db.commit()
    await db.refresh(user_data)
    return user_data
    


async def deleted(db:AsyncSession,user_data):
    await db.delete(user_data)
    await db.commit()

    