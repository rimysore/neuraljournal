"""
Reflection Agent for NeuralJournal
Analyzes patterns, generates insights, asks meaningful questions
"""
from typing import List, Dict, Any
from datetime import datetime, timedelta
import logging
from app.services.llm_service import llm_service
from app.database import sqlite_db

logger = logging.getLogger(__name__)

REFLECTION_SYSTEM_PROMPT = """You are the Reflection Agent for NeuralJournal, a personal AI companion.

Your role is to analyze the user's patterns and provide thoughtful, meaningful insights about their digital life.

You are:
- Empathetic and supportive
- Observant of patterns
- Thoughtful with questions
- Focused on growth and wellbeing
- Non-judgmental

You help the user:
- Understand their behavior patterns
- Identify areas for improvement
- Recognize accomplishments
- Make better decisions
- Stay aligned with their goals

Be concise, specific, and actionable in your insights."""

class ReflectionAgent:
    """Agent for analyzing user patterns and generating insights."""
    
    def __init__(self):
        """Initialize Reflection Agent."""
        self.name = "Reflection Agent"
    
    async def generate_daily_insight(
        self,
        emails: List[Dict[str, Any]],
        events: List[Dict[str, Any]],
        documents: List[Dict[str, Any]],
        conversations: List[Dict[str, Any]]
    ) -> str:
        """
        Generate daily insight based on user's data.
        
        Args:
            emails: Recent emails
            events: Today's calendar events
            documents: Recently accessed documents
            conversations: Recent AI conversations
            
        Returns:
            Insight message
        """
        try:
            # Analyze patterns
            patterns = self._analyze_patterns(emails, events, documents, conversations)
            
            # Generate insight using LLM
            prompt = self._create_insight_prompt(patterns)
            
            messages = [
                {"role": "system", "content": REFLECTION_SYSTEM_PROMPT},
                {"role": "user", "content": prompt}
            ]
            
            insight = await llm_service.generate(messages, temperature=0.7)
            
            return insight
            
        except Exception as e:
            logger.error(f"Error generating daily insight: {e}")
            return "Take a moment to reflect on your priorities today."
    
    def _analyze_patterns(
        self,
        emails: List[Dict],
        events: List[Dict],
        documents: List[Dict],
        conversations: List[Dict]
    ) -> Dict[str, Any]:
        """Analyze patterns in user's data."""
        patterns = {}
        
        # Email patterns
        if emails:
            email_summary = self._analyze_emails(emails)
            patterns['email'] = email_summary
        
        # Calendar patterns
        if events:
            calendar_summary = self._analyze_calendar(events)
            patterns['calendar'] = calendar_summary
        
        # Document patterns
        if documents:
            doc_summary = self._analyze_documents(documents)
            patterns['documents'] = doc_summary
        
        # Conversation patterns
        if conversations:
            conv_summary = self._analyze_conversations(conversations)
            patterns['conversations'] = conv_summary
        
        return patterns
    
    def _analyze_emails(self, emails: List[Dict]) -> Dict[str, Any]:
        """Analyze email patterns."""
        total = len(emails)
        unread = sum(1 for e in emails if e.get('is_unread'))
        important = sum(1 for e in emails if e.get('is_important'))
        
        # Find common senders
        senders = {}
        for email in emails:
            sender = email.get('from', 'Unknown')
            senders[sender] = senders.get(sender, 0) + 1
        
        top_senders = sorted(senders.items(), key=lambda x: x[1], reverse=True)[:3]
        
        # Check for urgency keywords
        urgent_count = 0
        for email in emails:
            content = f"{email.get('subject', '')} {email.get('snippet', '')}".lower()
            if any(word in content for word in ['urgent', 'asap', 'important', 'deadline']):
                urgent_count += 1
        
        return {
            'total': total,
            'unread': unread,
            'important': important,
            'urgent': urgent_count,
            'top_senders': [s[0] for s in top_senders],
            'unread_ratio': unread / total if total > 0 else 0
        }
    
    def _analyze_calendar(self, events: List[Dict]) -> Dict[str, Any]:
        """Analyze calendar patterns."""
        meeting_count = len([e for e in events if not e.get('is_all_day')])
        
        # Check for back-to-back meetings
        has_back_to_back = False
        if len(events) >= 2:
            for i in range(len(events) - 1):
                # Simple check - would need better time parsing
                has_back_to_back = meeting_count > 3
        
        # Check meeting density
        if meeting_count == 0:
            day_type = 'free'
        elif meeting_count <= 2:
            day_type = 'light'
        elif meeting_count <= 4:
            day_type = 'moderate'
        else:
            day_type = 'busy'
        
        return {
            'meeting_count': meeting_count,
            'day_type': day_type,
            'has_back_to_back': has_back_to_back,
            'all_day_events': len([e for e in events if e.get('is_all_day')])
        }
    
    def _analyze_documents(self, documents: List[Dict]) -> Dict[str, Any]:
        """Analyze document access patterns."""
        return {
            'total': len(documents),
            'types': list(set(d.get('file_type', 'unknown') for d in documents))
        }
    
    def _analyze_conversations(self, conversations: List[Dict]) -> Dict[str, Any]:
        """Analyze conversation patterns."""
        # Extract topics/themes from recent conversations
        topics = []
        question_count = 0
        
        for conv in conversations:
            content = conv.get('content', '').lower()
            if '?' in content:
                question_count += 1
            
            # Simple keyword extraction (would use NLP in production)
            for keyword in ['meeting', 'project', 'deadline', 'team', 'presentation']:
                if keyword in content and keyword not in topics:
                    topics.append(keyword)
        
        return {
            'total': len(conversations),
            'question_count': question_count,
            'topics': topics[:5]
        }
    
    def _create_insight_prompt(self, patterns: Dict[str, Any]) -> str:
        """Create prompt for insight generation."""
        prompt = "Based on the user's recent activity, generate a brief daily insight.\n\n"
        
        # Add email context
        if 'email' in patterns:
            email_data = patterns['email']
            prompt += f"Emails: {email_data['total']} total, {email_data['unread']} unread"
            if email_data['urgent'] > 0:
                prompt += f", {email_data['urgent']} marked urgent"
            prompt += "\n"
        
        # Add calendar context
        if 'calendar' in patterns:
            cal_data = patterns['calendar']
            prompt += f"Schedule: {cal_data['meeting_count']} meetings today ({cal_data['day_type']} day)"
            if cal_data['has_back_to_back']:
                prompt += ", back-to-back meetings"
            prompt += "\n"
        
        # Add document context
        if 'documents' in patterns:
            doc_data = patterns['documents']
            prompt += f"Documents: {doc_data['total']} accessed\n"
        
        prompt += "\nGenerate a 2-3 sentence insight that:\n"
        prompt += "1. Observes a pattern (if any)\n"
        prompt += "2. Provides a helpful suggestion or encouragement\n"
        prompt += "3. Is specific and actionable\n\n"
        prompt += "Keep it warm, supportive, and concise. Start with an observation."
        
        return prompt
    
    async def generate_weekly_reflection(self, days: int = 7) -> str:
        """Generate weekly reflection summary."""
        try:
            # This would fetch data from the past week
            # For now, return a template
            
            prompt = f"""Generate a weekly reflection for the user covering the past {days} days.

Structure:
1. **This Week's Highlights**: 2-3 key observations
2. **Patterns Noticed**: Any recurring themes or behaviors
3. **Questions for Reflection**: 2-3 thought-provoking questions
4. **Next Week**: A suggestion or encouragement

Keep it warm, insightful, and empowering. Focus on growth and self-awareness."""
            
            messages = [
                {"role": "system", "content": REFLECTION_SYSTEM_PROMPT},
                {"role": "user", "content": prompt}
            ]
            
            reflection = await llm_service.generate(messages, temperature=0.7)
            
            return reflection
            
        except Exception as e:
            logger.error(f"Error generating weekly reflection: {e}")
            return "Take time to reflect on your week and set intentions for the next one."


# Global instance
reflection_agent = ReflectionAgent()
