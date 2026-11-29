import os
from datetime import datetime, timedelta, timezone
import jwt
from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerificationError
from dotenv import load_dotenv

load_dotenv()
ALGORITHM = 'HS256'
PASSWORDS = PasswordHasher()


def secret_key():
    key = os.getenv('APP_SECRET_KEY', '')
    if len(key.encode()) < 32:
        raise RuntimeError('Set APP_SECRET_KEY to at least 32 bytes in .env')
    return key


def hash_password(password: str) -> str:
    return PASSWORDS.hash(password)


def verify_password(password: str, encoded: str) -> bool:
    try:
        return PASSWORDS.verify(encoded, password)
    except (VerificationError, InvalidHashError):
        return False


def create_token(user_id: int, kind: str) -> str:
    now = datetime.now(timezone.utc)
    lifetime = (timedelta(minutes=int(os.getenv('ACCESS_TOKEN_EXPIRE_MINUTES', '30')))
                if kind == 'access' else timedelta(days=int(os.getenv('REFRESH_TOKEN_EXPIRE_DAYS', '7'))))
    return jwt.encode({'sub': str(user_id), 'type': kind, 'iat': now, 'exp': now + lifetime},
                      secret_key(), algorithm=ALGORITHM)


def decode_token(token: str, kind: str) -> int:
    payload = jwt.decode(token, secret_key(), algorithms=[ALGORITHM],
                         options={'require': ['sub', 'type', 'iat', 'exp']})
    if payload['type'] != kind:
        raise jwt.InvalidTokenError('Wrong token type')
    return int(payload['sub'])


def token_pair(user_id: int) -> dict:
    return {'access_token': create_token(user_id, 'access'),
            'refresh_token': create_token(user_id, 'refresh'), 'token_type': 'bearer'}
