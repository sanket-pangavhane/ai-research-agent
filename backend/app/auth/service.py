from jose import JWTError

from app.auth.repository import UserRepository
from app.auth.schemas import LoginRequest, RegisterRequest, TokenPair
from app.core.dependencies import blacklist_token
from app.core.exceptions import (
    credentials_exception,
    email_exists_exception,
    invalid_credentials_exception,
)
from app.core.redis_client import get_redis
from app.core.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    verify_password,
)
from app.config import settings


class AuthService:
    def __init__(self, repo: UserRepository) -> None:
        self.repo = repo

    def register(self, data: RegisterRequest) -> TokenPair:
        if self.repo.get_by_email(data.email):
            raise email_exists_exception
        user = self.repo.create(
            email=data.email,
            password=data.password,
            full_name=data.full_name,
        )
        return self._issue_tokens(str(user.id))

    def login(self, data: LoginRequest) -> TokenPair:
        user = self.repo.get_by_email(data.email)
        if not user or not verify_password(
            data.password, user.hashed_password
        ):
            raise invalid_credentials_exception
        return self._issue_tokens(str(user.id))

    def refresh(self, refresh_token: str) -> TokenPair:
        try:
            payload = decode_token(refresh_token)
            user_id: str = payload.get("sub")
            token_type: str = payload.get("type")
            jti: str = payload.get("jti")

            if user_id is None or token_type != "refresh":
                raise credentials_exception

            r = get_redis()
            if r.get(f"blacklist:{jti}"):
                raise credentials_exception

            ttl = settings.REFRESH_TOKEN_EXPIRE_DAYS * 86400
            r.setex(f"blacklist:{jti}", ttl, "1")

        except JWTError:
            raise credentials_exception

        return self._issue_tokens(user_id)

    def logout(self, token: str) -> None:
        blacklist_token(token)

    def _issue_tokens(self, user_id: str) -> TokenPair:
        return TokenPair(
            access_token=create_access_token(user_id),
            refresh_token=create_refresh_token(user_id),
        )
