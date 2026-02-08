"""
Gmail Connector for NeuralJournal
Handles OAuth authentication and email syncing
"""
import os
import pickle
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
import base64
import logging

logger = logging.getLogger(__name__)

# Gmail API scopes
SCOPES = ['https://www.googleapis.com/auth/gmail.readonly']

class GmailConnector:
    """Gmail connector for fetching and processing emails."""
    
    def __init__(self, credentials_file: str = "credentials.json", token_file: str = "token.pickle"):
        """
        Initialize Gmail connector.
        
        Args:
            credentials_file: Path to OAuth credentials JSON
            token_file: Path to save/load token
        """
        self.credentials_file = credentials_file
        self.token_file = token_file
        self.creds = None
        self.service = None
    
    def authenticate(self) -> bool:
        """
        Authenticate with Gmail using OAuth 2.0.
        
        Returns:
            True if authentication successful
        """
        try:
            # Load existing token if available
            if os.path.exists(self.token_file):
                with open(self.token_file, 'rb') as token:
                    self.creds = pickle.load(token)
            
            # If no valid credentials, get new ones
            if not self.creds or not self.creds.valid:
                if self.creds and self.creds.expired and self.creds.refresh_token:
                    self.creds.refresh(Request())
                else:
                    flow = InstalledAppFlow.from_client_secrets_file(
                        self.credentials_file, SCOPES
                    )
                    self.creds = flow.run_local_server(port=0)
                
                # Save the credentials for next run
                with open(self.token_file, 'wb') as token:
                    pickle.dump(self.creds, token)
            
            # Build Gmail service
            self.service = build('gmail', 'v1', credentials=self.creds)
            logger.info("Gmail authentication successful")
            return True
            
        except Exception as e:
            logger.error(f"Gmail authentication failed: {e}")
            return False
    
    def fetch_recent_emails(self, days: int = 1, max_results: int = 50) -> List[Dict[str, Any]]:
        """
        Fetch recent emails from the last N days.
        
        Args:
            days: Number of days to look back
            max_results: Maximum emails to fetch
            
        Returns:
            List of email dictionaries
        """
        if not self.service:
            if not self.authenticate():
                return []
        
        try:
            # Calculate date range
            after_date = datetime.now() - timedelta(days=days)
            query = f'after:{after_date.strftime("%Y/%m/%d")}'
            
            # Fetch message IDs
            results = self.service.users().messages().list(
                userId='me',
                q=query,
                maxResults=max_results
            ).execute()
            
            messages = results.get('messages', [])
            
            if not messages:
                logger.info("No messages found")
                return []
            
            # Fetch full message details
            emails = []
            for msg in messages:
                email_data = self._get_email_details(msg['id'])
                if email_data:
                    emails.append(email_data)
            
            logger.info(f"Fetched {len(emails)} emails")
            return emails
            
        except Exception as e:
            logger.error(f"Error fetching emails: {e}")
            return []
    
    def _get_email_details(self, msg_id: str) -> Optional[Dict[str, Any]]:
        """Get detailed information about a specific email."""
        try:
            message = self.service.users().messages().get(
                userId='me',
                id=msg_id,
                format='full'
            ).execute()
            
            # Extract headers
            headers = message['payload'].get('headers', [])
            subject = self._get_header(headers, 'Subject')
            sender = self._get_header(headers, 'From')
            date = self._get_header(headers, 'Date')
            to = self._get_header(headers, 'To')
            
            # Extract body
            body = self._get_email_body(message['payload'])
            
            # Check if unread
            labels = message.get('labelIds', [])
            is_unread = 'UNREAD' in labels
            is_important = 'IMPORTANT' in labels
            
            return {
                'id': msg_id,
                'subject': subject or '(No Subject)',
                'from': sender or 'Unknown',
                'to': to or '',
                'date': date or '',
                'body': body or '',
                'snippet': message.get('snippet', ''),
                'is_unread': is_unread,
                'is_important': is_important,
                'labels': labels
            }
            
        except Exception as e:
            logger.error(f"Error getting email details: {e}")
            return None
    
    def _get_header(self, headers: List[Dict], name: str) -> Optional[str]:
        """Extract specific header value."""
        for header in headers:
            if header['name'].lower() == name.lower():
                return header['value']
        return None
    
    def _get_email_body(self, payload: Dict) -> str:
        """Extract email body from payload."""
        body = ""
        
        if 'parts' in payload:
            # Multipart email
            for part in payload['parts']:
                if part['mimeType'] == 'text/plain':
                    if 'data' in part['body']:
                        body = base64.urlsafe_b64decode(
                            part['body']['data']
                        ).decode('utf-8')
                        break
                elif part['mimeType'] == 'text/html' and not body:
                    if 'data' in part['body']:
                        body = base64.urlsafe_b64decode(
                            part['body']['data']
                        ).decode('utf-8')
        else:
            # Simple email
            if 'data' in payload['body']:
                body = base64.urlsafe_b64decode(
                    payload['body']['data']
                ).decode('utf-8')
        
        return body
    
    def get_unread_count(self) -> int:
        """Get count of unread emails."""
        if not self.service:
            if not self.authenticate():
                return 0
        
        try:
            results = self.service.users().messages().list(
                userId='me',
                q='is:unread',
                maxResults=1
            ).execute()
            
            return results.get('resultSizeEstimate', 0)
            
        except Exception as e:
            logger.error(f"Error getting unread count: {e}")
            return 0
    
    def get_important_emails(self, days: int = 1) -> List[Dict[str, Any]]:
        """Get important/flagged emails from last N days."""
        if not self.service:
            if not self.authenticate():
                return []
        
        try:
            after_date = datetime.now() - timedelta(days=days)
            query = f'is:important after:{after_date.strftime("%Y/%m/%d")}'
            
            results = self.service.users().messages().list(
                userId='me',
                q=query,
                maxResults=20
            ).execute()
            
            messages = results.get('messages', [])
            
            emails = []
            for msg in messages:
                email_data = self._get_email_details(msg['id'])
                if email_data:
                    emails.append(email_data)
            
            return emails
            
        except Exception as e:
            logger.error(f"Error fetching important emails: {e}")
            return []
    
    def summarize_emails(self, emails: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Summarize email data for morning briefing.
        
        Returns:
            Summary statistics and important emails
        """
        total = len(emails)
        unread = sum(1 for e in emails if e['is_unread'])
        important = [e for e in emails if e['is_important']]
        
        # Find emails that might need response
        needs_response = []
        response_keywords = ['?', 'please respond', 'urgent', 'asap', 'need', 'can you']
        
        for email in emails:
            content = f"{email['subject']} {email['snippet']}".lower()
            if any(keyword in content for keyword in response_keywords):
                needs_response.append(email)
        
        return {
            'total_count': total,
            'unread_count': unread,
            'important_count': len(important),
            'needs_response_count': len(needs_response),
            'important_emails': important[:5],  # Top 5
            'needs_response': needs_response[:5],  # Top 5
            'senders': list(set(e['from'] for e in emails))[:10]  # Top senders
        }


# Global instance
gmail_connector = GmailConnector()
