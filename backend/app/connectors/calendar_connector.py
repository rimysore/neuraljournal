"""
Google Calendar Connector for NeuralJournal
Handles calendar events and meeting context
"""
import os
import pickle
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
import logging
import pytz

logger = logging.getLogger(__name__)

# Calendar API scopes
SCOPES = ['https://www.googleapis.com/auth/calendar.readonly']

class CalendarConnector:
    """Google Calendar connector for fetching events."""
    
    def __init__(self, credentials_file: str = "credentials.json", token_file: str = "calendar_token.pickle"):
        """
        Initialize Calendar connector.
        
        Args:
            credentials_file: Path to OAuth credentials JSON
            token_file: Path to save/load token
        """
        self.credentials_file = credentials_file
        self.token_file = token_file
        self.creds = None
        self.service = None
    
    def authenticate(self) -> bool:
        """Authenticate with Google Calendar using OAuth 2.0."""
        try:
            # Load existing token
            if os.path.exists(self.token_file):
                with open(self.token_file, 'rb') as token:
                    self.creds = pickle.load(token)
            
            # Refresh or get new credentials
            if not self.creds or not self.creds.valid:
                if self.creds and self.creds.expired and self.creds.refresh_token:
                    self.creds.refresh(Request())
                else:
                    flow = InstalledAppFlow.from_client_secrets_file(
                        self.credentials_file, SCOPES
                    )
                    self.creds = flow.run_local_server(port=0)
                
                # Save credentials
                with open(self.token_file, 'wb') as token:
                    pickle.dump(self.creds, token)
            
            # Build Calendar service
            self.service = build('calendar', 'v3', credentials=self.creds)
            logger.info("Calendar authentication successful")
            return True
            
        except Exception as e:
            logger.error(f"Calendar authentication failed: {e}")
            return False
    
    def get_todays_events(self, timezone: str = 'America/New_York') -> List[Dict[str, Any]]:
        """
        Get all events for today.
        
        Args:
            timezone: User's timezone
            
        Returns:
            List of event dictionaries
        """
        if not self.service:
            if not self.authenticate():
                return []
        
        try:
            # Get today's date range in user's timezone
            tz = pytz.timezone(timezone)
            now = datetime.now(tz)
            start_of_day = now.replace(hour=0, minute=0, second=0, microsecond=0)
            end_of_day = now.replace(hour=23, minute=59, second=59, microsecond=999999)
            
            # Fetch events
            events_result = self.service.events().list(
                calendarId='primary',
                timeMin=start_of_day.isoformat(),
                timeMax=end_of_day.isoformat(),
                singleEvents=True,
                orderBy='startTime'
            ).execute()
            
            events = events_result.get('items', [])
            
            formatted_events = []
            for event in events:
                formatted_events.append(self._format_event(event, tz))
            
            logger.info(f"Fetched {len(formatted_events)} events for today")
            return formatted_events
            
        except Exception as e:
            logger.error(f"Error fetching today's events: {e}")
            return []
    
    def get_upcoming_events(self, days: int = 7, timezone: str = 'America/New_York') -> List[Dict[str, Any]]:
        """Get events for the next N days."""
        if not self.service:
            if not self.authenticate():
                return []
        
        try:
            tz = pytz.timezone(timezone)
            now = datetime.now(tz)
            future = now + timedelta(days=days)
            
            events_result = self.service.events().list(
                calendarId='primary',
                timeMin=now.isoformat(),
                timeMax=future.isoformat(),
                singleEvents=True,
                orderBy='startTime'
            ).execute()
            
            events = events_result.get('items', [])
            
            formatted_events = []
            for event in events:
                formatted_events.append(self._format_event(event, tz))
            
            logger.info(f"Fetched {len(formatted_events)} upcoming events")
            return formatted_events
            
        except Exception as e:
            logger.error(f"Error fetching upcoming events: {e}")
            return []
    
    def _format_event(self, event: Dict, tz: pytz.timezone) -> Dict[str, Any]:
        """Format event data for processing."""
        # Get start time
        start = event['start'].get('dateTime', event['start'].get('date'))
        end = event['end'].get('dateTime', event['end'].get('date'))
        
        # Parse datetime
        if 'T' in start:
            start_dt = datetime.fromisoformat(start.replace('Z', '+00:00'))
            end_dt = datetime.fromisoformat(end.replace('Z', '+00:00'))
            start_dt = start_dt.astimezone(tz)
            end_dt = end_dt.astimezone(tz)
            start_time = start_dt.strftime('%I:%M %p')
            end_time = end_dt.strftime('%I:%M %p')
            is_all_day = False
        else:
            start_time = 'All day'
            end_time = ''
            is_all_day = True
        
        return {
            'id': event['id'],
            'summary': event.get('summary', '(No title)'),
            'description': event.get('description', ''),
            'location': event.get('location', ''),
            'start_time': start_time,
            'end_time': end_time,
            'is_all_day': is_all_day,
            'attendees': [a.get('email') for a in event.get('attendees', [])],
            'organizer': event.get('organizer', {}).get('email', ''),
            'link': event.get('htmlLink', ''),
            'raw_start': start,
            'raw_end': end
        }
    
    def summarize_day(self, events: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Summarize day's events for morning briefing.
        
        Returns:
            Summary of the day
        """
        if not events:
            return {
                'total_events': 0,
                'message': 'No events scheduled today',
                'free_day': True
            }
        
        # Categorize events
        meetings = []
        all_day_events = []
        
        for event in events:
            if event['is_all_day']:
                all_day_events.append(event)
            else:
                meetings.append(event)
        
        # Find busy periods
        busy_count = len(meetings)
        has_lunch_break = self._check_lunch_break(meetings)
        
        # Identify important meetings (with multiple attendees)
        important_meetings = [
            m for m in meetings 
            if len(m['attendees']) > 2 or 'investor' in m['summary'].lower() or 'ceo' in m['summary'].lower()
        ]
        
        return {
            'total_events': len(events),
            'meeting_count': busy_count,
            'all_day_count': len(all_day_events),
            'important_meetings': important_meetings,
            'has_lunch_break': has_lunch_break,
            'events': events,
            'day_type': self._classify_day(busy_count)
        }
    
    def _check_lunch_break(self, meetings: List[Dict]) -> bool:
        """Check if there's a lunch break (11:30 AM - 1:30 PM)."""
        # Simple check: see if any meeting overlaps lunch time
        for meeting in meetings:
            start = meeting['start_time']
            # Parse time (this is simplified - would need better parsing)
            if '12:' in start or '1:' in start and 'PM' in start:
                return False
        return True
    
    def _classify_day(self, meeting_count: int) -> str:
        """Classify the day based on meeting count."""
        if meeting_count == 0:
            return 'free'
        elif meeting_count <= 2:
            return 'light'
        elif meeting_count <= 4:
            return 'moderate'
        elif meeting_count <= 6:
            return 'busy'
        else:
            return 'packed'


# Global instance
calendar_connector = CalendarConnector()
