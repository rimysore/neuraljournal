from fastapi import APIRouter, HTTPException
from typing import Dict, Any
import logging
from app.agents.briefing_scheduler import briefing_scheduler

logger = logging.getLogger(__name__)
router = APIRouter()


@router.get("/latest")
async def get_latest_briefing():
    """Get the latest morning briefing."""
    try:
        briefing = await briefing_scheduler.get_latest_briefing()
        return briefing
    except Exception as e:
        logger.error(f"Error fetching briefing: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/generate")
async def generate_briefing_now():
    """Generate a new morning briefing immediately."""
    try:
        await briefing_scheduler.generate_briefing_now()
        briefing = briefing_scheduler.latest_briefing
        return {
            "message": "Briefing generated successfully",
            "briefing": briefing
        }
    except Exception as e:
        logger.error(f"Error generating briefing: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/formatted")
async def get_formatted_briefing():
    """Get latest briefing formatted as readable text."""
    try:
        from app.agents.morning_briefing_orchestrator import morning_briefing_orchestrator
        
        briefing = await briefing_scheduler.get_latest_briefing()
        formatted = morning_briefing_orchestrator.format_briefing_for_display(briefing)
        
        return {
            "formatted_text": formatted,
            "briefing": briefing
        }
    except Exception as e:
        logger.error(f"Error formatting briefing: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/settings")
async def update_briefing_settings(
    time: str = "07:00",
    timezone: str = "America/Indiana/Indianapolis"
):
    """Update briefing schedule settings."""
    try:
        briefing_scheduler.set_briefing_time(time)
        briefing_scheduler.set_timezone(timezone)
        
        return {
            "message": "Settings updated successfully",
            "time": time,
            "timezone": timezone
        }
    except Exception as e:
        logger.error(f"Error updating settings: {e}")
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/status")
async def get_briefing_status():
    """Get scheduler status and settings."""
    return {
        "scheduler_running": briefing_scheduler.scheduler.running,
        "scheduled_time": briefing_scheduler.briefing_time,
        "timezone": briefing_scheduler.timezone,
        "has_latest_briefing": briefing_scheduler.latest_briefing is not None,
        "next_run": briefing_scheduler.scheduler.get_jobs()[0].next_run_time.isoformat() if briefing_scheduler.scheduler.get_jobs() else None
    }
