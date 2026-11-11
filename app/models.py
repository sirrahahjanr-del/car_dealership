from sqlalchemy.orm import Mapped,mapped_column
from app.database import Base
from sqlalchemy import ForeignKey

class User(Base):

    __tablename__ = "user"

    id : Mapped[int] = mapped_column(primary_key=True)
    username : Mapped[str] = mapped_column()
    email : Mapped[str] = mapped_column(unique=True)
    hash_password : Mapped[str]



class Vehcile(Base):

    __tablename__ = "vechile"

    id: Mapped[int] = mapped_column(primary_key=True)
    company_name: Mapped[str]
    model:Mapped[str]
    owner_id:Mapped[int] = mapped_column(ForeignKey("user.id"))
