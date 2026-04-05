from datetime import datetime, timezone

from fastapi import Depends
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError
from sqlalchemy.orm import Session

from app.auth.models import User
from app.core.exceptions import credentials_exception
from app.core.redis_client import get_redis
from app.core.security import decode_token
from app.db.session import get_db

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login")


def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db),
) -> User:
    from app.auth.repository import UserRepository

    try:
        payload = decode_token(token)
        user_id: str = payload.get("sub")
        token_type: str = payload.get("type")
        jti: str = payload.get("jti")

        if user_id is None or token_type != "access":
            raise credentials_exception

        r = get_redis()
        if r.get(f"blacklist:{jti}"):
            raise credentials_exception

    except JWTError:
        raise credentials_exception

    repo = UserRepository(db)
    user = repo.get_by_id(user_id)
    if user is None or not user.is_active:
        raise credentials_exception
    return user


def blacklist_token(token: str) -> None:
    try:
        payload = decode_token(token)
        jti: str = payload.get("jti")
        exp: int = payload.get("exp")
        if jti and exp:
            now = int(datetime.now(timezone.utc).timestamp())
            ttl = max(exp - now, 0)
            if ttl > 0:
                get_redis().setex(f"blacklist:{jti}", ttl, "1")
    except JWTError:
        pass
