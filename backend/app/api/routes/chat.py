"""
Chat endpoints for NeuralJournal API.
"""
from fastapi import APIRouter, HTTPException
from typing import List
import uuid
import logging

from app.models.schemas import (
    ChatRequest,
    ChatResponse,
    Message,
    MessageRole
)
from app.database import sqlite_db
from app.services.rag_service import rag_service
from app.services.llm_service import llm_service
from app.models.prompts import MEMORY_AGENT_SYSTEM_PROMPT, format_memory_prompt

logger = logging.getLogger(__name__)
router = APIRouter()


@router.post("/send", response_model=ChatResponse)
async def send_message(request: ChatRequest):
    """
    Send a message and get AI response.
    
    This is the main chat endpoint that:
    1. Retrieves relevant context from memory (if use_memory=True)
    2. Generates response using LLM
    3. Stores conversation history
    """
    try:
        # Get or create conversation ID
        conversation_id = request.conversation_id or str(uuid.uuid4())
        
        # Create conversation if it doesn't exist
        existing_conversation = sqlite_db.get_conversation(conversation_id)
        if not existing_conversation:
            sqlite_db.create_conversation(conversation_id, title=request.message[:50])
        
        # Retrieve context from memory if enabled
        context = ""
        sources = []
        
        if request.use_memory:
            logger.info(f"Retrieving context for query: {request.message[:100]}...")
            
            retrieved_results = rag_service.retrieve(
                query=request.message,
                top_k=5
            )
            
            if retrieved_results:
                context = rag_service.format_context(retrieved_results)
                sources = [
                    {
                        "content": r["content"][:200] + "...",
                        "source": r["metadata"].get("filename", "Unknown"),
                        "similarity": r["similarity_score"]
                    }
                    for r in retrieved_results
                ]
                logger.info(f"Retrieved {len(sources)} relevant sources")
            else:
                context = "No relevant information found in memory."
        
        # Generate LLM response
        if context:
            # Use memory agent with context
            prompt = format_memory_prompt(request.message, context)
            messages = [
                {"role": "system", "content": MEMORY_AGENT_SYSTEM_PROMPT},
                {"role": "user", "content": prompt}
            ]
        else:
            # Direct response without memory
            messages = [
                {"role": "system", "content": MEMORY_AGENT_SYSTEM_PROMPT},
                {"role": "user", "content": request.message}
            ]
        
        logger.info("Generating LLM response...")
        response_text = await llm_service.generate(messages)
        
        # Store messages in database
        user_message_id = str(uuid.uuid4())
        assistant_message_id = str(uuid.uuid4())
        
        sqlite_db.add_message(
            message_id=user_message_id,
            conversation_id=conversation_id,
            role=MessageRole.USER.value,
            content=request.message
        )
        
        sqlite_db.add_message(
            message_id=assistant_message_id,
            conversation_id=conversation_id,
            role=MessageRole.ASSISTANT.value,
            content=response_text,
            metadata={"sources": sources}
        )
        
        logger.info("Chat response generated successfully")
        
        return ChatResponse(
            response=response_text,
            sources=sources,
            conversation_id=conversation_id,
            agent_used=request.agent_type or "memory",
            metadata={
                "context_used": bool(context),
                "sources_count": len(sources)
            }
        )
    
    except Exception as e:
        logger.error(f"Error in chat endpoint: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/conversations/{conversation_id}")
async def get_conversation_history(conversation_id: str):
    """Get conversation history."""
    try:
        conversation = sqlite_db.get_conversation(conversation_id)
        if not conversation:
            raise HTTPException(status_code=404, detail="Conversation not found")
        
        messages = sqlite_db.get_conversation_messages(conversation_id)
        
        return {
            "conversation": conversation,
            "messages": messages
        }
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting conversation: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/conversations/{conversation_id}")
async def delete_conversation(conversation_id: str):
    """Delete a conversation."""
    # This would require additional database functions
    return {"message": "Not implemented yet"}
