from typing import Annotated

from fastapi import APIRouter, Depends
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from app.auth.models import User
from app.auth.repository import UserRepository
from app.auth.schemas import (
    LoginRequest,
    RefreshRequest,
    RegisterRequest,
    TokenPair,
    UserResponse,
)
from app.auth.service import AuthService
from app.core.dependencies import get_current_user
from app.db.session import get_db

router = APIRouter(prefix="/api/auth", tags=["Auth"])

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login")


def get_service(db: Annotated[Session, Depends(get_db)]) -> AuthService:
    return AuthService(UserRepository(db))


ServiceDep = Annotated[AuthService, Depends(get_service)]
TokenDep = Annotated[str, Depends(oauth2_scheme)]
CurrentUserDep = Annotated[User, Depends(get_current_user)]


@router.post("/register", status_code=201)
def register(data: RegisterRequest, service: ServiceDep) -> TokenPair:
    return service.register(data)


@router.post("/login")
def login(data: LoginRequest, service: ServiceDep) -> TokenPair:
    return service.login(data)


@router.post("/refresh")
def refresh(data: RefreshRequest, service: ServiceDep) -> TokenPair:
    return service.refresh(data.refresh_token)


@router.post("/logout", status_code=204)
def logout(token: TokenDep, service: ServiceDep) -> None:
    service.logout(token)


@router.get("/me", response_model=UserResponse)
def me(current_user: CurrentUserDep) -> User:
    return current_user
