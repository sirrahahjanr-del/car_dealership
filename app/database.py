from sqlalchemy.ext.asyncio import create_async_engine,async_sessionmaker

from sqlalchemy.orm import DeclarativeBase
from app.setting import setting


engine = create_async_engine(setting.db_url)

local_session = async_sessionmaker(engine,expire_on_commit=False)


class Base(DeclarativeBase):
    pass


