"""
Morning Briefing Orchestrator for NeuralJournal
Combines Gmail, Calendar, Reflection Agent, and Documents
Generates comprehensive daily briefing
"""
from typing import Dict, Any, Optional
from datetime import datetime
import logging
import pytz
from app.connectors.gmail_connector import gmail_connector
from app.connectors.calendar_connector import calendar_connector
from app.agents.reflection_agent import reflection_agent
from app.database import sqlite_db
from app.services.llm_service import llm_service

logger = logging.getLogger(__name__)

class MorningBriefingOrchestrator:
    """Orchestrates morning briefing generation."""
    
    def __init__(self):
        """Initialize orchestrator."""
        self.name = "Morning Briefing Orchestrator"
    
    async def generate_briefing(
        self,
        timezone: str = 'America/Indiana/Indianapolis',  # Columbus, Indiana
        user_location: str = 'Columbus, Indiana'
    ) -> Dict[str, Any]:
        """
        Generate comprehensive morning briefing.
        
        Args:
            timezone: User's timezone
            user_location: User's location
            
        Returns:
            Briefing data dictionary
        """
        logger.info(f"Generating morning briefing for {user_location}")
        
        try:
            # Get current time in user's timezone
            tz = pytz.timezone(timezone)
            now = datetime.now(tz)
            
            # Fetch data from all sources
            briefing_data = await self._gather_data(timezone)
            
            # Generate AI-powered summary
            briefing_summary = await self._generate_summary(briefing_data, now)
            
            # Combine everything
            briefing = {
                'generated_at': now.isoformat(),
                'date': now.strftime('%A, %B %d, %Y'),
                'time': now.strftime('%I:%M %p'),
                'location': user_location,
                'timezone': timezone,
                'summary': briefing_summary,
                'data': briefing_data,
                'greeting': self._get_greeting(now)
            }
            
            logger.info("Morning briefing generated successfully")
            return briefing
            
        except Exception as e:
            logger.error(f"Error generating morning briefing: {e}")
            return self._get_fallback_briefing(timezone)
    
    async def _gather_data(self, timezone: str) -> Dict[str, Any]:
        """Gather data from all sources."""
        data = {}
        
        # Fetch emails (last 24 hours)
        try:
            emails = gmail_connector.fetch_recent_emails(days=1, max_results=50)
            email_summary = gmail_connector.summarize_emails(emails)
            data['emails'] = email_summary
            logger.info(f"Fetched {len(emails)} emails")
        except Exception as e:
            logger.warning(f"Could not fetch emails: {e}")
            data['emails'] = {'total_count': 0, 'error': str(e)}
        
        # Fetch today's calendar events
        try:
            events = calendar_connector.get_todays_events(timezone)
            calendar_summary = calendar_connector.summarize_day(events)
            data['calendar'] = calendar_summary
            logger.info(f"Fetched {len(events)} calendar events")
        except Exception as e:
            logger.warning(f"Could not fetch calendar: {e}")
            data['calendar'] = {'total_events': 0, 'error': str(e)}
        
        # Get recent documents
        try:
            documents = sqlite_db.get_all_documents()
            data['documents'] = {
                'total': len(documents),
                'recent': documents[:5] if documents else []
            }
        except Exception as e:
            logger.warning(f"Could not fetch documents: {e}")
            data['documents'] = {'total': 0}
        
        # Get recent conversations
        try:
            # This would fetch recent conversations from the database
            # For now, placeholder
            data['conversations'] = {'total': 0}
        except Exception as e:
            logger.warning(f"Could not fetch conversations: {e}")
            data['conversations'] = {'total': 0}
        
        return data
    
    async def _generate_summary(self, data: Dict[str, Any], now: datetime) -> Dict[str, Any]:
        """Generate AI-powered summary of the day."""
        summary = {}
        
        # Email summary
        email_data = data.get('emails', {})
        if email_data.get('total_count', 0) > 0:
            summary['email_summary'] = self._format_email_summary(email_data)
        else:
            summary['email_summary'] = "📧 No new emails"
        
        # Calendar summary
        calendar_data = data.get('calendar', {})
        if calendar_data.get('total_events', 0) > 0:
            summary['calendar_summary'] = self._format_calendar_summary(calendar_data)
        else:
            summary['calendar_summary'] = "📅 No events scheduled today"
        
        # Generate reflection/insight
        try:
            insight = await reflection_agent.generate_daily_insight(
                emails=email_data.get('important_emails', []),
                events=calendar_data.get('events', []),
                documents=data.get('documents', {}).get('recent', []),
                conversations=[]
            )
            summary['daily_insight'] = insight
        except Exception as e:
            logger.error(f"Could not generate insight: {e}")
            summary['daily_insight'] = "Focus on what matters most today."
        
        # Generate action items
        summary['action_items'] = self._generate_action_items(data)
        
        return summary
    
    def _format_email_summary(self, email_data: Dict[str, Any]) -> str:
        """Format email summary."""
        total = email_data.get('total_count', 0)
        unread = email_data.get('unread_count', 0)
        important = email_data.get('important_count', 0)
        needs_response = email_data.get('needs_response_count', 0)
        
        summary = f"📧 **Email Update**\n"
        summary += f"- {total} emails in last 24 hours\n"
        
        if unread > 0:
            summary += f"- {unread} unread\n"
        
        if important > 0:
            summary += f"- {important} marked important\n"
        
        if needs_response > 0:
            summary += f"- {needs_response} may need response\n"
        
        # Add important emails
        important_emails = email_data.get('important_emails', [])
        if important_emails:
            summary += "\n**Priority Emails:**\n"
            for email in important_emails[:3]:
                sender = email.get('from', 'Unknown').split('<')[0].strip()
                subject = email.get('subject', 'No subject')[:50]
                summary += f"- {sender}: {subject}\n"
        
        return summary
    
    def _format_calendar_summary(self, calendar_data: Dict[str, Any]) -> str:
        """Format calendar summary."""
        meeting_count = calendar_data.get('meeting_count', 0)
        day_type = calendar_data.get('day_type', 'unknown')
        events = calendar_data.get('events', [])
        
        summary = f"📅 **Today's Schedule** ({day_type.title()} Day)\n"
        summary += f"- {meeting_count} meeting{'s' if meeting_count != 1 else ''} scheduled\n"
        
        if not calendar_data.get('has_lunch_break', True) and meeting_count > 2:
            summary += "- ⚠️ No lunch break - consider blocking time\n"
        
        # List events
        if events:
            summary += "\n**Schedule:**\n"
            for event in events:
                time = event.get('start_time', '')
                title = event.get('summary', 'Untitled')
                summary += f"- {time}: {title}\n"
        
        # Highlight important meetings
        important = calendar_data.get('important_meetings', [])
        if important:
            summary += "\n**Key Meetings:**\n"
            for meeting in important:
                summary += f"- {meeting.get('start_time')}: {meeting.get('summary')}\n"
        
        return summary
    
    def _generate_action_items(self, data: Dict[str, Any]) -> list:
        """Generate suggested action items."""
        actions = []
        
        # Email-based actions
        email_data = data.get('emails', {})
        needs_response = email_data.get('needs_response', [])
        if needs_response:
            for email in needs_response[:2]:
                sender = email.get('from', 'Unknown').split('<')[0].strip()
                actions.append(f"Reply to {sender}'s email")
        
        # Calendar-based actions
        calendar_data = data.get('calendar', {})
        important_meetings = calendar_data.get('important_meetings', [])
        if important_meetings:
            first_meeting = important_meetings[0]
            actions.append(f"Prepare for {first_meeting.get('summary')} at {first_meeting.get('start_time')}")
        
        # Document-based actions
        # Could suggest reviewing recent documents
        
        if not actions:
            actions.append("Review your priorities for today")
        
        return actions[:5]  # Max 5 actions
    
    def _get_greeting(self, now: datetime) -> str:
        """Get time-appropriate greeting."""
        hour = now.hour
        
        if hour < 12:
            return "Good morning"
        elif hour < 17:
            return "Good afternoon"
        else:
            return "Good evening"
    
    def _get_fallback_briefing(self, timezone: str) -> Dict[str, Any]:
        """Get fallback briefing if generation fails."""
        tz = pytz.timezone(timezone)
        now = datetime.now(tz)
        
        return {
            'generated_at': now.isoformat(),
            'date': now.strftime('%A, %B %d, %Y'),
            'time': now.strftime('%I:%M %p'),
            'greeting': self._get_greeting(now),
            'summary': {
                'email_summary': "Unable to fetch emails",
                'calendar_summary': "Unable to fetch calendar",
                'daily_insight': "Have a great day!",
                'action_items': ["Check your email", "Review your calendar"]
            },
            'data': {},
            'error': True
        }
    
    def format_briefing_for_display(self, briefing: Dict[str, Any]) -> str:
        """Format briefing as readable text."""
        output = []
        
        # Header
        output.append(f"⚡ {briefing['greeting']}!")
        output.append(f"📅 {briefing['date']}")
        output.append("")
        
        # Summary sections
        summary = briefing.get('summary', {})
        
        if 'email_summary' in summary:
            output.append(summary['email_summary'])
            output.append("")
        
        if 'calendar_summary' in summary:
            output.append(summary['calendar_summary'])
            output.append("")
        
        if 'daily_insight' in summary:
            output.append("💭 **Daily Insight**")
            output.append(summary['daily_insight'])
            output.append("")
        
        if 'action_items' in summary:
            output.append("🎯 **Suggested Actions**")
            for i, action in enumerate(summary['action_items'], 1):
                output.append(f"{i}. {action}")
        
        return "\n".join(output)


# Global instance
morning_briefing_orchestrator = MorningBriefingOrchestrator()
