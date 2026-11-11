from app.models import User
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

async def get_by_email(db:AsyncSession,email):
    data = await db.execute(select(User).where(User.email == email))
    return data.scalar_one_or_none()



async def create_user(db:AsyncSession,data):
    new_data = User(username = data.username,email = data.email,hash_password = data.password)
    db.add(new_data)
    await db.commit()
    await db.refresh(new_data)
    return new_data

