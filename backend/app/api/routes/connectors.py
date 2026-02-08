"""
Data connectors endpoints (Gmail, Calendar, etc.)
"""
from fastapi import APIRouter, HTTPException
from typing import List
import logging

from app.models.schemas import ConnectorInfo, ConnectorType, ConnectorStatus
from app.database import sqlite_db

logger = logging.getLogger(__name__)
router = APIRouter()


@router.get("/list")
async def list_connectors():
    """List all available connectors and their status."""
    connectors = []
    
    for connector_type in [ConnectorType.GMAIL, ConnectorType.CALENDAR, ConnectorType.GITHUB]:
        status_info = sqlite_db.get_connector_status(connector_type.value)
        
        if status_info:
            connectors.append(ConnectorInfo(
                connector_type=connector_type,
                status=ConnectorStatus(status_info["status"]),
                last_sync=status_info.get("last_sync"),
                items_synced=status_info.get("items_synced", 0),
                error_message=status_info.get("error_message")
            ))
        else:
            connectors.append(ConnectorInfo(
                connector_type=connector_type,
                status=ConnectorStatus.DISCONNECTED,
                items_synced=0
            ))
    
    return {"connectors": connectors}


@router.get("/{connector_type}/status")
async def get_connector_status(connector_type: str):
    """Get status of a specific connector."""
    status_info = sqlite_db.get_connector_status(connector_type)
    
    if not status_info:
        return {
            "connector_type": connector_type,
            "status": "disconnected",
            "message": "Connector not configured"
        }
    
    return status_info


@router.post("/{connector_type}/sync")
async def sync_connector(connector_type: str):
    """
    Trigger sync for a connector.
    
    NOTE: This is a placeholder. Actual implementation in Day 2.
    """
    return {
        "message": f"Sync for {connector_type} will be implemented in Day 2",
        "status": "pending"
    }


@router.post("/{connector_type}/connect")
async def connect_connector(connector_type: str):
    """
    Connect/authenticate a connector.
    
    NOTE: This is a placeholder. OAuth flow will be implemented in Day 2.
    """
    return {
        "message": f"Connection for {connector_type} will be implemented in Day 2",
        "auth_url": "OAuth flow coming in Day 2"
    }


@router.delete("/{connector_type}/disconnect")
async def disconnect_connector(connector_type: str):
    """Disconnect a connector."""
    sqlite_db.update_connector_status(
        connector_type=connector_type,
        status="disconnected",
        items_synced=0
    )
    
    return {"message": f"{connector_type} disconnected successfully"}
