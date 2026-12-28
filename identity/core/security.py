import jwt
from uuid import uuid4
from pwdlib import PasswordHash
from datetime import timezone, timedelta, datetime
from identity.core.config import setting

password_hasher=PasswordHash.recommended()

def hash_password(pwd:str)->str:
    return password_hasher.hash(pwd)

def verify_password(hashed_pwd:str, pwd:str)->bool:
    return password_hasher.verify(pwd, hashed_pwd)

def create_jwt(user_data:dict)->str:
    payload=user_data.copy()
    iat=datetime.now(timezone.utc)
    exp=iat+timedelta(seconds=setting.JWT_EXPIRATION)
    payload.update({'iat':iat, 'exp':exp, 'jti':uuid4().hex}) # jti: lets us revoke this token
    return jwt.encode(payload, setting.JWT_SECRET, algorithm=setting.JWT_ALGORITHM)

def decode_jwt(token:str)->dict:
    return jwt.decode(
        token,
        setting.JWT_SECRET,
        algorithms=[setting.JWT_ALGORITHM],
        options={'require':['sub', 'exp', 'jti']}
    )

if __name__=='__main__':
    """ print(secrets.token_hex(32))
    password:str='1234'
    hash:str=hash_password(password)
    print(hash)
    print(verify_password(hash, password)) """