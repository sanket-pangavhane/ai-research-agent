from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from fastapi.responses import Response
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from app.auth.models import User
from app.auth.repository import UserRepository
from app.core.dependencies import get_current_user
from app.core.security import decode_token
from app.db.session import get_db
from app.research.repository import ReportRepository
from app.research.schemas import ReportResponse, StartResearchRequest
from app.research.service import ResearchService

_oauth2 = OAuth2PasswordBearer(tokenUrl="/api/auth/login", auto_error=False)


def get_pdf_user(
    db: Annotated[Session, Depends(get_db)],
    header_token: Annotated[str | None, Depends(_oauth2)] = None,
    token: Annotated[str | None, Query()] = None,
) -> User:
    raw = header_token or token
    if not raw:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Not authenticated")
    try:
        payload = decode_token(raw)
        user_id: str = payload.get("sub")
    except Exception:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")
    user = UserRepository(db).get_by_id(user_id)
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found")
    return user

router = APIRouter(prefix="/api/research", tags=["Research"])

CurrentUserDep = Annotated[User, Depends(get_current_user)]


def get_service(
    db: Annotated[Session, Depends(get_db)],
) -> ResearchService:
    return ResearchService(ReportRepository(db))


ServiceDep = Annotated[ResearchService, Depends(get_service)]


@router.post("/start", status_code=202)
def start_research(
    data: StartResearchRequest,
    current_user: CurrentUserDep,
    service: ServiceDep,
) -> ReportResponse:
    return service.start(current_user.id, data)


@router.get("/history")
def get_history(
    current_user: CurrentUserDep,
    service: ServiceDep,
) -> list[ReportResponse]:
    return service.list_reports(current_user.id)


@router.get("/{report_id}/export/pdf")
def export_pdf(
    report_id: UUID,
    current_user: Annotated[User, Depends(get_pdf_user)],
    service: ServiceDep,
) -> Response:
    pdf_bytes = service.export_pdf(report_id, current_user.id)
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={
            "Content-Disposition": (
                f"attachment; filename=report-{report_id}.pdf"
            )
        },
    )


@router.get("/{report_id}")
def get_report(
    report_id: UUID,
    current_user: CurrentUserDep,
    service: ServiceDep,
) -> ReportResponse:
    return service.get(report_id, current_user.id)


@router.delete("/{report_id}", status_code=204)
def delete_report(
    report_id: UUID,
    current_user: CurrentUserDep,
    service: ServiceDep,
) -> None:
    service.delete(report_id, current_user.id)
