from pydantic import BaseModel,ConfigDict


class UserCreate(BaseModel):

    username: str
    email: str
    password:str


class UserResponse(BaseModel):

    id: int
    username: str
    email: str

    model_config = ConfigDict(from_attributes=True)


class UserUpdate(BaseModel):
    username: str
    email:str


class VechileCreate(BaseModel):

   
    company_name: str
    model: str


class VechileResponse(BaseModel):
    id: int
    company_name: str
    model: str
    owner_id: int

    model_config = ConfigDict(from_attributes=True)


