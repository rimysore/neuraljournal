"""
SQLite Database for NeuralJournal metadata storage.
Stores conversation history, document metadata, and user preferences.
"""
import sqlite3
from typing import List, Dict, Any, Optional
import json
import logging
from datetime import datetime
from pathlib import Path
from app.config import settings

logger = logging.getLogger(__name__)


def get_connection():
    """Get database connection."""
    conn = sqlite3.connect(settings.SQLITE_DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Initialize database with required tables."""
    try:
        logger.info("Initializing SQLite database...")
        
        conn = get_connection()
        cursor = conn.cursor()
        
        # Conversations table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS conversations (
                id TEXT PRIMARY KEY,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                title TEXT,
                metadata TEXT
            )
        """)
        
        # Messages table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS messages (
                id TEXT PRIMARY KEY,
                conversation_id TEXT NOT NULL,
                role TEXT NOT NULL,
                content TEXT NOT NULL,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                metadata TEXT,
                FOREIGN KEY (conversation_id) REFERENCES conversations (id)
            )
        """)
        
        # Documents table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS documents (
                id TEXT PRIMARY KEY,
                filename TEXT NOT NULL,
                file_type TEXT NOT NULL,
                file_size INTEGER,
                upload_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                source TEXT DEFAULT 'upload',
                status TEXT DEFAULT 'processed',
                chunks_count INTEGER DEFAULT 0,
                metadata TEXT
            )
        """)
        
        # Connectors table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS connectors (
                id TEXT PRIMARY KEY,
                connector_type TEXT NOT NULL UNIQUE,
                status TEXT DEFAULT 'disconnected',
                last_sync TIMESTAMP,
                items_synced INTEGER DEFAULT 0,
                credentials TEXT,
                error_message TEXT,
                metadata TEXT
            )
        """)
        
        # User preferences table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS user_preferences (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Create indexes
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_messages_conversation 
            ON messages(conversation_id)
        """)
        
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_documents_upload_date 
            ON documents(upload_date DESC)
        """)
        
        conn.commit()
        conn.close()
        
        logger.info("SQLite database initialized successfully")
        
    except Exception as e:
        logger.error(f"Error initializing database: {e}")
        raise


# ===================================
# Conversation Functions
# ===================================

def create_conversation(conversation_id: str, title: str = None, metadata: dict = None) -> str:
    """Create a new conversation."""
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO conversations (id, title, metadata)
            VALUES (?, ?, ?)
        """, (conversation_id, title, json.dumps(metadata or {})))
        
        conn.commit()
        conn.close()
        
        return conversation_id
        
    except Exception as e:
        logger.error(f"Error creating conversation: {e}")
        raise


def get_conversation(conversation_id: str) -> Optional[Dict[str, Any]]:
    """Get conversation by ID."""
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        cursor.execute("SELECT * FROM conversations WHERE id = ?", (conversation_id,))
        row = cursor.fetchone()
        conn.close()
        
        if row:
            return {
                "id": row["id"],
                "created_at": row["created_at"],
                "updated_at": row["updated_at"],
                "title": row["title"],
                "metadata": json.loads(row["metadata"]) if row["metadata"] else {}
            }
        return None
        
    except Exception as e:
        logger.error(f"Error getting conversation: {e}")
        return None


# ===================================
# Message Functions
# ===================================

def add_message(
    message_id: str,
    conversation_id: str,
    role: str,
    content: str,
    metadata: dict = None
) -> str:
    """Add a message to a conversation."""
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO messages (id, conversation_id, role, content, metadata)
            VALUES (?, ?, ?, ?, ?)
        """, (message_id, conversation_id, role, content, json.dumps(metadata or {})))
        
        # Update conversation timestamp
        cursor.execute("""
            UPDATE conversations SET updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
        """, (conversation_id,))
        
        conn.commit()
        conn.close()
        
        return message_id
        
    except Exception as e:
        logger.error(f"Error adding message: {e}")
        raise


def get_conversation_messages(conversation_id: str) -> List[Dict[str, Any]]:
    """Get all messages for a conversation."""
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT * FROM messages 
            WHERE conversation_id = ?
            ORDER BY timestamp ASC
        """, (conversation_id,))
        
        rows = cursor.fetchall()
        conn.close()
        
        messages = []
        for row in rows:
            messages.append({
                "id": row["id"],
                "conversation_id": row["conversation_id"],
                "role": row["role"],
                "content": row["content"],
                "timestamp": row["timestamp"],
                "metadata": json.loads(row["metadata"]) if row["metadata"] else {}
            })
        
        return messages
        
    except Exception as e:
        logger.error(f"Error getting messages: {e}")
        return []


# ===================================
# Document Functions
# ===================================

def add_document(
    document_id: str,
    filename: str,
    file_type: str,
    file_size: int,
    chunks_count: int = 0,
    source: str = "upload",
    metadata: dict = None
) -> str:
    """Add document metadata."""
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO documents 
            (id, filename, file_type, file_size, source, chunks_count, metadata)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            document_id, filename, file_type, file_size,
            source, chunks_count, json.dumps(metadata or {})
        ))
        
        conn.commit()
        conn.close()
        
        return document_id
        
    except Exception as e:
        logger.error(f"Error adding document: {e}")
        raise


def get_all_documents() -> List[Dict[str, Any]]:
    """Get all documents."""
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        cursor.execute("SELECT * FROM documents ORDER BY upload_date DESC")
        rows = cursor.fetchall()
        conn.close()
        
        documents = []
        for row in rows:
            documents.append({
                "id": row["id"],
                "filename": row["filename"],
                "file_type": row["file_type"],
                "file_size": row["file_size"],
                "upload_date": row["upload_date"],
                "source": row["source"],
                "status": row["status"],
                "chunks_count": row["chunks_count"],
                "metadata": json.loads(row["metadata"]) if row["metadata"] else {}
            })
        
        return documents
        
    except Exception as e:
        logger.error(f"Error getting documents: {e}")
        return []


# ===================================
# Connector Functions
# ===================================

def update_connector_status(
    connector_type: str,
    status: str,
    items_synced: int = 0,
    error_message: str = None
) -> None:
    """Update connector status."""
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT OR REPLACE INTO connectors 
            (id, connector_type, status, last_sync, items_synced, error_message)
            VALUES (?, ?, ?, CURRENT_TIMESTAMP, ?, ?)
        """, (connector_type, connector_type, status, items_synced, error_message))
        
        conn.commit()
        conn.close()
        
    except Exception as e:
        logger.error(f"Error updating connector status: {e}")
        raise


def get_connector_status(connector_type: str) -> Optional[Dict[str, Any]]:
    """Get connector status."""
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        cursor.execute("SELECT * FROM connectors WHERE connector_type = ?", (connector_type,))
        row = cursor.fetchone()
        conn.close()
        
        if row:
            return {
                "connector_type": row["connector_type"],
                "status": row["status"],
                "last_sync": row["last_sync"],
                "items_synced": row["items_synced"],
                "error_message": row["error_message"]
            }
        return None
        
    except Exception as e:
        logger.error(f"Error getting connector status: {e}")
        return None
