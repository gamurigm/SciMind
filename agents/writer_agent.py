"""
Writer Agent - LangChain/LangGraph Node for SLR drafting.
Refactored to use WriterService.
"""
import logging
from typing import Any, Dict
from app.services.writer_service import writer_service
import time
from datetime import datetime, timezone

from app.utils.workflow_timing import merge_timings, write_timing_log, format_duration

try:
    import logfire
except Exception:  # pragma: no cover
    logfire = None

logger = logging.getLogger("scimind.agents.writer")

async def writer_node(state: Any) -> Dict[str, Any]:
    """
    LangGraph node that generates the final SLR report (Markdown and PDF).
    Delegates all business logic to WriterService.
    """
    logger.info("--- Writer Agent: Generating Report ---")

    phase = "writer"
    started_at = datetime.now(timezone.utc).isoformat()
    t0 = time.perf_counter()
    
    # Extract session_id early for logging
    session_id = (getattr(state, "graph_session_id", None) or getattr(state, "session_id", "latest")) if not isinstance(state, dict) else (state.get("graph_session_id") or state.get("session_id", "latest"))

    def _log_timings(timings_dict):
        if "started_at" in timings_dict:
            try:
                start_dt = datetime.fromisoformat(timings_dict["started_at"].replace('Z', '+00:00'))
                end_dt = datetime.now(timezone.utc)
                total_s = (end_dt - start_dt).total_seconds()
                timings_dict["total_seconds"] = round(total_s, 6)
                timings_dict["ended_at"] = end_dt.isoformat()
                timings_dict["total_minutes"] = round(total_s / 60, 2)
                timings_dict["total_duration"] = format_duration(total_s)
            except Exception:
                pass
        if session_id:
            write_timing_log(session_id, timings_dict)

    try:
        # Call the service to handle the heavy lifting
        if logfire:
            with logfire.span("workflow.phase", phase=phase):
                result = await writer_service.generate_report(state)
        else:
            result = await writer_service.generate_report(state)
        
        if "error" in result:
            logger.error(f"Writer Service Error: {result['error']}")
            ended_at = datetime.now(timezone.utc).isoformat()
            dt = round(time.perf_counter() - t0, 6)
            timings_existing = (state.get("timings") or {}) if isinstance(state, dict) else (getattr(state, "timings", {}) or {})
            timings = merge_timings(
                timings_existing,
                {
                    "phases": {
                        phase: {
                            "started_at": started_at,
                            "ended_at": ended_at,
                            "seconds": dt,
                            "error": str(result.get("error")),
                        }
                    }
                },
            )
            _log_timings(timings)
            return {
                "draft_sections": {"Error": result["error"]},
                "current_step": "complete",
                "timings": timings
            }
            
        logger.info("--- Report Generation Successful ---")

        ended_at = datetime.now(timezone.utc).isoformat()
        dt = round(time.perf_counter() - t0, 6)
        timings_existing = (state.get("timings") or {}) if isinstance(state, dict) else (getattr(state, "timings", {}) or {})
        timings = merge_timings(
            timings_existing,
            {
                "phases": {
                    phase: {
                        "started_at": started_at,
                        "ended_at": ended_at,
                        "seconds": dt,
                    }
                }
            },
        )
        _log_timings(timings)
        if isinstance(result, dict):
            result["timings"] = timings
        return result
        
    except Exception as e:
        logger.error(f"Critic writer agent error: {str(e)}", exc_info=True)
        
        # Attempt to generate an error report on disk so the UI shows something
        try:
            session_id = (getattr(state, "graph_session_id", None) or getattr(state, "session_id", "latest")) if not isinstance(state, dict) else (state.get("graph_session_id") or state.get("session_id", "latest"))
            query = getattr(state, "query", "Unknown Query") if not isinstance(state, dict) else state.get("query", "Unknown Query")
            
            await writer_service.generate_error_report(session_id, query, f"Internal processing error: {str(e)}")
        except Exception as inner_e:
            logger.error(f"Failed to write error report: {str(inner_e)}")

        # Log timings even on error
        ended_at = datetime.now(timezone.utc).isoformat()
        dt = round(time.perf_counter() - t0, 6)
        timings_existing = (state.get("timings") or {}) if isinstance(state, dict) else (getattr(state, "timings", {}) or {})
        timings = merge_timings(
            timings_existing,
            {
                "phases": {
                    phase: {
                        "started_at": started_at,
                        "ended_at": ended_at,
                        "seconds": dt,
                        "error": str(e),
                    }
                }
            },
        )
        _log_timings(timings)

        return {
            "draft_sections": {"Error": f"Internal processing error: {str(e)}"},
            "current_step": "complete",
            "timings": timings
        }
