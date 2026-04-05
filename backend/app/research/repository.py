from datetime import datetime, timezone
from uuid import UUID

from sqlalchemy.orm import Session

from app.research.models import AgentLog, Report, ResearchStatus


class ReportRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def create(
        self, user_id: UUID, topic: str, depth: str
    ) -> Report:
        report = Report(user_id=user_id, topic=topic, depth=depth)
        self.db.add(report)
        self.db.commit()
        self.db.refresh(report)
        return report

    def get_by_id(self, report_id: UUID) -> Report | None:
        return (
            self.db.query(Report)
            .filter(Report.id == report_id)
            .first()
        )

    def get_by_id_and_user(
        self, report_id: UUID, user_id: UUID
    ) -> Report | None:
        return (
            self.db.query(Report)
            .filter(Report.id == report_id, Report.user_id == user_id)
            .first()
        )

    def list_by_user(self, user_id: UUID) -> list[Report]:
        return (
            self.db.query(Report)
            .filter(Report.user_id == user_id)
            .order_by(Report.created_at.desc())
            .all()
        )

    def update_status(
        self, report_id: UUID, status: ResearchStatus
    ) -> None:
        self.db.query(Report).filter(Report.id == report_id).update(
            {"status": status}
        )
        self.db.commit()

    def update_result(
        self,
        report_id: UUID,
        markdown: str,
        quality_score: float,
    ) -> None:
        self.db.query(Report).filter(Report.id == report_id).update(
            {
                "result_markdown": markdown,
                "quality_score": quality_score,
                "status": ResearchStatus.COMPLETED,
                "completed_at": datetime.now(timezone.utc),
            }
        )
        self.db.commit()

    def mark_failed(
        self, report_id: UUID, error_message: str
    ) -> None:
        self.db.query(Report).filter(Report.id == report_id).update(
            {
                "status": ResearchStatus.FAILED,
                "error_message": error_message,
            }
        )
        self.db.commit()

    def add_agent_log(
        self,
        report_id: UUID,
        agent_name: str,
        action: str,
        data: dict | None = None,
    ) -> AgentLog:
        log = AgentLog(
            report_id=report_id,
            agent_name=agent_name,
            action=action,
            data=data,
        )
        self.db.add(log)
        self.db.commit()
        return log

    def delete(self, report: Report) -> None:
        self.db.delete(report)
        self.db.commit()
