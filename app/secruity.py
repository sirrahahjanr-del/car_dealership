from pwdlib import PasswordHash
from datetime import datetime,timedelta,timezone
import jwt
from jwt.exceptions import InvalidTokenError
from app.setting import setting
from fastapi import HTTPException

password_hash = PasswordHash.recommended()


def hash_password(plain):
    return password_hash.hash(plain)


def verify_password(plain,hash):
    return password_hash.verify(plain,hash)


def create_access_token(sub:int):
    expire = datetime.now(timezone.utc)+ timedelta(minutes=setting.token_access_minutes)
    payload = {"sub": str(sub), "exp" : expire}
    return jwt.encode(payload,setting.secret_key,algorithm=setting.algorithm)

def create_refresh_token(sub:int):
    expire = datetime.now(timezone.utc)+ timedelta(days=setting.token_access_minutes)
    payload = {"sub": str(sub), "exp" : expire,"type": "refresh"}
    return jwt.encode(payload,setting.secret_key,algorithm=setting.algorithm)


def decode_token(token:str):
    try:
        return jwt.decode(token,setting.secret_key,algorithms=[setting.algorithm])

    except (InvalidTokenError,ValueError,TypeError):
        raise HTTPException(400,detail="Some thing wrong with the token")

