from passlib.context import CryptContext
from datetime import datetime, timedelta
from src.config import Config
from itsdangerous import URLSafeTimedSerializer
import jwt
import uuid
import logging

password_context = CryptContext(schemes=["bcrypt"])

ACCESS_TOKEN_EXPIRE_SECONDS = 30 * 60 * 24
REFRESH_TOKEN_EXPIRE_SECONDS = 2*24*60*60 # 2 days
def hash_password(password:str) -> str:
    hash = password_context.hash(password)
    return hash

def verify_password(password:str, hashed_password:str) -> bool:
    return password_context.verify(password, hashed_password)

def create_access_token(user_data:dict, expiry: timedelta = ACCESS_TOKEN_EXPIRE_SECONDS, refresh:bool = False) -> str:
    payload = {
        'user': user_data,
        'exp': datetime.now() + timedelta(seconds=expiry),
        'jti': str(uuid.uuid4()),
        'refresh': refresh
        }
    token = jwt.encode(payload=payload, key=Config.JWT_SECRET, algorithm=Config.JWT_ALGORITHM)
    return token

def decode_token(token:str) -> dict:
    try:
        token_data = jwt.decode(jwt=token, 
                    key=Config.JWT_SECRET, 
                    algorithms=[Config.JWT_ALGORITHM])
        return token_data

    except jwt.PyJWTError as e:
        logging.exception(e)
        return None

    # except Exception as e:
    #     logging.exception(e)
    #     print(e)
    #     return None

serializer = URLSafeTimedSerializer(secret_key=Config.JWT_SECRET, salt="email-configuration")
salt = "email-configuration"

def create_url_safe_token(data:dict) -> str:
    
    token = serializer.dumps(data)
    return token

def decode_url_safe_token(token:str) -> dict | None:
    try:
        payload = serializer.loads(token)
        return payload
    except Exception as e:
        logging.error(str(e))
        return None
