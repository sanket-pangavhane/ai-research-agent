import json
import redis as sync_redis
from app.config import settings
from app.db.session import SessionLocal
from app.graph.state import AgentState
from app.graph.workflow import build_graph
from app.research.models import ResearchStatus
from app.research.repository import ReportRepository
from app.tasks.celery_app import celery_app

_redis = sync_redis.from_url(settings.REDIS_URL, decode_responses=True)


def _publish(report_id: str, event: str, data: dict) -> None:
    message = json.dumps({"event": event, "data": data})
    _redis.publish(f"research:{report_id}", message)


@celery_app.task(bind=True, name="tasks.run_research")
def run_research_task(
    self,
    report_id: str,
    user_id: str,
    topic: str,
    depth: str,
) -> None:
    db = SessionLocal()
    repo = ReportRepository(db)

    try:
        repo.update_status(report_id, ResearchStatus.RUNNING)
        _publish(report_id, "status", {"status": "running"})

        graph = build_graph()

        initial_state: AgentState = {
            "topic": topic,
            "depth": depth,
            "report_id": report_id,
            "user_id": user_id,
            "search_queries": [],
            "research_plan": "",
            "search_results": [],
            "analyzed_content": "",
            "key_facts": [],
            "verified_facts": [],
            "disputed_facts": [],
            "draft_report": "",
            "final_report": "",
            "quality_score": 0.0,
            "evaluation_feedback": "",
            "needs_revision": False,
            "revision_count": 0,
            "current_agent": "orchestrator",
            "messages": [],
            "errors": [],
        }

        final_state: AgentState = initial_state

        for chunk in graph.stream(initial_state):
            for node_name, node_output in chunk.items():
                _publish(
                    report_id,
                    "agent_progress",
                    {
                        "agent": node_name,
                        "status": "completed",
                        "quality_score": node_output.get(
                            "quality_score"
                        ),
                    },
                )
                final_state = {**final_state, **node_output}

        repo.update_result(
            report_id=report_id,
            markdown=final_state["final_report"],
            quality_score=final_state["quality_score"],
        )
        _publish(
            report_id,
            "completed",
            {
                "status": "completed",
                "quality_score": final_state["quality_score"],
            },
        )

    except Exception as exc:
        error_msg = str(exc)
        repo.mark_failed(report_id, error_msg)
        _publish(
            report_id, "failed", {"status": "failed", "error": error_msg}
        )

    finally:
        db.close()
