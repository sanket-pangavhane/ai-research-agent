import io
from uuid import UUID

import markdown as md
from fastapi import HTTPException, status
from weasyprint import HTML

from app.core.exceptions import not_found_exception
from app.research.models import ResearchStatus
from app.research.repository import ReportRepository
from app.research.schemas import ReportResponse, StartResearchRequest


_PDF_STYLE = """
body { font-family: Arial, sans-serif; margin: 40px; line-height: 1.6; }
h1   { color: #2c3e50; }
h2   { color: #34495e; border-bottom: 1px solid #eee; padding-bottom: 5px; }
table { border-collapse: collapse; width: 100%; }
th, td { border: 1px solid #ddd; padding: 8px; text-align: left; }
th { background-color: #f4f4f4; }
code { background-color: #f4f4f4; padding: 2px 4px; border-radius: 3px; }
pre  { background-color: #f4f4f4; padding: 10px; border-radius: 5px; }
"""


def _markdown_to_pdf(markdown_text: str, title: str) -> bytes:
    html_body = md.markdown(
        markdown_text,
        extensions=["tables", "fenced_code", "toc"],
    )
    full_html = (
        f"<!DOCTYPE html><html><head>"
        f'<meta charset="utf-8"><title>{title}</title>'
        f"<style>{_PDF_STYLE}</style>"
        f"</head><body>{html_body}</body></html>"
    )
    buf = io.BytesIO()
    HTML(string=full_html).write_pdf(buf)
    return buf.getvalue()


class ResearchService:
    def __init__(self, repo: ReportRepository) -> None:
        self.repo = repo

    def start(
        self, user_id: UUID, data: StartResearchRequest
    ) -> ReportResponse:
        report = self.repo.create(
            user_id=user_id,
            topic=data.topic,
            depth=data.depth.value,
        )
        from app.tasks.research_task import run_research_task

        run_research_task.delay(
            report_id=str(report.id),
            user_id=str(user_id),
            topic=data.topic,
            depth=data.depth.value,
        )
        return ReportResponse.model_validate(report)

    def get(self, report_id: UUID, user_id: UUID) -> ReportResponse:
        report = self.repo.get_by_id_and_user(report_id, user_id)
        if not report:
            raise not_found_exception
        return ReportResponse.model_validate(report)

    def list_reports(self, user_id: UUID) -> list[ReportResponse]:
        reports = self.repo.list_by_user(user_id)
        return [ReportResponse.model_validate(r) for r in reports]

    def delete(self, report_id: UUID, user_id: UUID) -> None:
        report = self.repo.get_by_id_and_user(report_id, user_id)
        if not report:
            raise not_found_exception
        self.repo.delete(report)

    def export_pdf(self, report_id: UUID, user_id: UUID) -> bytes:
        report = self.repo.get_by_id_and_user(report_id, user_id)
        if not report:
            raise not_found_exception
        if report.status != ResearchStatus.COMPLETED:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Report is not completed yet",
            )
        return _markdown_to_pdf(
            report.result_markdown, report.topic
        )
