"""
Scheduler for NeuralJournal
Handles automatic morning briefing generation
"""
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from datetime import datetime
import pytz
import logging
from app.agents.morning_briefing_orchestrator import morning_briefing_orchestrator
from app.database import sqlite_db
import json

logger = logging.getLogger(__name__)

class BriefingScheduler:
    """Scheduler for automatic morning briefings."""
    
    def __init__(self):
        """Initialize scheduler."""
        self.scheduler = AsyncIOScheduler()
        self.timezone = 'America/Indiana/Indianapolis'  # Columbus, Indiana
        self.briefing_time = '07:00'  # 7 AM local time
        self.latest_briefing = None
    
    def start(self):
        """Start the scheduler."""
        try:
            # Schedule morning briefing
            hour, minute = self.briefing_time.split(':')
            
            self.scheduler.add_job(
                self.generate_and_store_briefing,
                CronTrigger(
                    hour=int(hour),
                    minute=int(minute),
                    timezone=self.timezone
                ),
                id='morning_briefing',
                name='Daily Morning Briefing',
                replace_existing=True
            )
            
            self.scheduler.start()
            logger.info(f"Scheduler started. Morning briefing set for {self.briefing_time} {self.timezone}")
            
        except Exception as e:
            logger.error(f"Error starting scheduler: {e}")
    
    def stop(self):
        """Stop the scheduler."""
        self.scheduler.shutdown()
        logger.info("Scheduler stopped")
    
    async def generate_and_store_briefing(self):
        """Generate briefing and store it."""
        try:
            logger.info("Generating scheduled morning briefing...")
            
            # Generate briefing
            briefing = await morning_briefing_orchestrator.generate_briefing(
                timezone=self.timezone,
                user_location='Columbus, Indiana'
            )
            
            # Store in database
            self._store_briefing(briefing)
            
            # Cache latest briefing
            self.latest_briefing = briefing
            
            logger.info("Morning briefing generated and stored successfully")
            
        except Exception as e:
            logger.error(f"Error in scheduled briefing generation: {e}")
    
    def _store_briefing(self, briefing: dict):
        """Store briefing in database."""
        try:
            conn = sqlite_db.get_connection()
            cursor = conn.cursor()
            
            # Create table if not exists
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS morning_briefings (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    date TEXT NOT NULL,
                    generated_at TEXT NOT NULL,
                    briefing_data TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Insert briefing
            cursor.execute("""
                INSERT INTO morning_briefings (date, generated_at, briefing_data)
                VALUES (?, ?, ?)
            """, (
                briefing['date'],
                briefing['generated_at'],
                json.dumps(briefing)
            ))
            
            conn.commit()
            conn.close()
            
        except Exception as e:
            logger.error(f"Error storing briefing: {e}")
    
    async def get_latest_briefing(self):
        """Get the latest morning briefing."""
        # Check cache first
        if self.latest_briefing:
            return self.latest_briefing
        
        # Try to get from database
        try:
            conn = sqlite_db.get_connection()
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT briefing_data FROM morning_briefings
                ORDER BY created_at DESC
                LIMIT 1
            """)
            
            row = cursor.fetchone()
            conn.close()
            
            if row:
                briefing = json.loads(row[0])
                self.latest_briefing = briefing
                return briefing
            
        except Exception as e:
            logger.error(f"Error fetching latest briefing: {e}")
        
        # If no briefing exists, generate one now
        logger.info("No cached briefing found, generating new one...")
        briefing = await morning_briefing_orchestrator.generate_briefing(
            timezone=self.timezone,
            user_location='Columbus, Indiana'
        )
        self.latest_briefing = briefing
        return briefing
    
    async def generate_briefing_now(self):
        """Generate briefing immediately (manual trigger)."""
        return await self.generate_and_store_briefing()
    
    def set_briefing_time(self, time_str: str):
        """
        Update briefing time.
        
        Args:
            time_str: Time in HH:MM format (24-hour)
        """
        try:
            self.briefing_time = time_str
            
            # Reschedule
            if self.scheduler.running:
                self.scheduler.remove_job('morning_briefing')
                hour, minute = time_str.split(':')
                
                self.scheduler.add_job(
                    self.generate_and_store_briefing,
                    CronTrigger(
                        hour=int(hour),
                        minute=int(minute),
                        timezone=self.timezone
                    ),
                    id='morning_briefing',
                    name='Daily Morning Briefing',
                    replace_existing=True
                )
                
                logger.info(f"Briefing time updated to {time_str}")
            
        except Exception as e:
            logger.error(f"Error updating briefing time: {e}")
    
    def set_timezone(self, timezone: str):
        """Update user's timezone."""
        try:
            # Validate timezone
            pytz.timezone(timezone)
            self.timezone = timezone
            
            # Reschedule with new timezone
            if self.scheduler.running:
                self.set_briefing_time(self.briefing_time)
            
            logger.info(f"Timezone updated to {timezone}")
            
        except Exception as e:
            logger.error(f"Error updating timezone: {e}")


# Global instance
briefing_scheduler = BriefingScheduler()
