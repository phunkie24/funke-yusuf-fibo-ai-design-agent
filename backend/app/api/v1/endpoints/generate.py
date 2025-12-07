"""
FastAPI endpoints for image generation and refinement
"""
from fastapi import APIRouter, HTTPException, Depends, BackgroundTasks
from uuid import UUID, uuid4
from typing import Dict, Any
from loguru import logger

from app.schemas.models import (
    GenerateRequest, RefineRequest, GenerationResult,
    WorkflowResponse, GenerationStatus
)
from app.services.intent_parser.parser import IntentParserService
from app.services.workflow_generator.generator import WorkflowGeneratorService
from app.services.bria_client import get_bria_client
from app.services.agentic_engine.engine import get_agentic_engine
from app.core.config import settings

router = APIRouter(prefix="/generate", tags=["generation"])

# Service instances (in production, use dependency injection)
intent_parser = IntentParserService()
workflow_generator = WorkflowGeneratorService()

# In-memory storage (in production, use database)
sessions: Dict[UUID, Dict[str, Any]] = {}


@router.post("/", response_model=GenerationResult, status_code=202)
async def generate_image(
    request: GenerateRequest,
    background_tasks: BackgroundTasks
):
    """
    Generate image from natural language prompt
    
    - **prompt**: Natural language design request
    - Returns session_id for tracking generation status
    """
    session_id = uuid4()
    
    logger.info(f"New generation request - Session: {session_id}")
    logger.debug(f"Prompt: {request.prompt}")
    
    try:
        # Initialize session
        sessions[session_id] = {
            "status": GenerationStatus.PENDING,
            "prompt": request.prompt,
            "workflow": None,
            "image_url": None,
            "iteration_number": 1,
            "error": None
        }
        
        # Queue background task for generation
        background_tasks.add_task(
            process_generation,
            session_id=session_id,
            prompt=request.prompt
        )
        
        return GenerationResult(
            session_id=session_id,
            status=GenerationStatus.PENDING,
            iteration_number=1
        )
        
    except Exception as e:
        logger.error(f"Error creating generation task: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{session_id}", response_model=GenerationResult)
async def get_generation_status(session_id: UUID):
    """
    Get status of image generation
    
    - **session_id**: Session ID from generate request
    - Returns current status and result if completed
    """
    if session_id not in sessions:
        raise HTTPException(status_code=404, detail="Session not found")
    
    session = sessions[session_id]
    
    return GenerationResult(
        session_id=session_id,
        status=session["status"],
        image_url=session.get("image_url"),
        workflow=session.get("workflow"),
        iteration_number=session.get("iteration_number", 1),
        error_message=session.get("error")
    )


@router.post("/refine", response_model=GenerationResult, status_code=202)
async def refine_image(
    request: RefineRequest,
    background_tasks: BackgroundTasks
):
    """
    Refine existing generation based on feedback
    
    - **session_id**: Original session ID
    - **feedback**: Natural language feedback for refinement
    - Returns new session_id for refined generation
    """
    # Validate original session exists
    if request.session_id not in sessions:
        raise HTTPException(status_code=404, detail="Original session not found")
    
    original_session = sessions[request.session_id]
    
    if original_session["status"] != GenerationStatus.COMPLETED:
        raise HTTPException(
            status_code=400,
            detail="Original generation must be completed before refinement"
        )
    
    # Create new session for refinement
    new_session_id = uuid4()
    
    logger.info(f"Refinement request - Original: {request.session_id}, New: {new_session_id}")
    logger.debug(f"Feedback: {request.feedback}")
    
    try:
        # Initialize refinement session
        sessions[new_session_id] = {
            "status": GenerationStatus.PENDING,
            "prompt": original_session["prompt"],
            "original_session_id": str(request.session_id),
            "feedback": request.feedback,
            "workflow": None,
            "image_url": None,
            "iteration_number": original_session["iteration_number"] + 1,
            "error": None
        }
        
        # Queue background task for refinement
        background_tasks.add_task(
            process_refinement,
            session_id=new_session_id,
            original_session_id=request.session_id,
            feedback=request.feedback
        )
        
        return GenerationResult(
            session_id=new_session_id,
            status=GenerationStatus.PENDING,
            iteration_number=sessions[new_session_id]["iteration_number"]
        )
        
    except Exception as e:
        logger.error(f"Error creating refinement task: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/workflow/{session_id}", response_model=WorkflowResponse)
async def get_workflow(session_id: UUID):
    """
    Get complete workflow for a session
    
    - **session_id**: Session ID
    - Returns workflow details and iteration history
    """
    if session_id not in sessions:
        raise HTTPException(status_code=404, detail="Session not found")
    
    session = sessions[session_id]
    
    if not session.get("workflow"):
        raise HTTPException(status_code=404, detail="Workflow not available yet")
    
    # Get iteration history
    agentic_engine = get_agentic_engine()
    history = agentic_engine.get_iteration_history(str(session_id))
    
    return WorkflowResponse(
        workflow=session["workflow"],
        iterations=history,
        total_iterations=len(history)
    )


# Background task functions
async def process_generation(session_id: UUID, prompt: str):
    """
    Background task to process image generation
    
    Phase 1: Basic generation
    Phase 2: Add agentic capabilities
    Phase 3: Add advanced features
    """
    try:
        logger.info(f"Processing generation for session {session_id}")
        
        # Update status
        sessions[session_id]["status"] = GenerationStatus.PROCESSING
        
        # Phase 1: Parse intent
        logger.info("Phase 1: Parsing intent...")
        intent = await intent_parser.parse(prompt)
        
        # Phase 1: Generate workflow
        logger.info("Phase 1: Generating workflow...")
        workflow = workflow_generator.generate_workflow(
            intent=intent,
            user_intent=prompt,
            iteration_number=1
        )
        
        sessions[session_id]["workflow"] = workflow
        
        # Phase 1: Generate platform schema
        logger.info("Phase 1: Creating FIBO schema...")
        fibo_schema = workflow_generator.generate_platform_schema(workflow)
        
        # Phase 1: Call Bria FIBO API
        logger.info("Phase 1: Calling Bria FIBO API...")
        bria_client = get_bria_client()
        result = await bria_client.generate_image(fibo_schema, sync=True)
        
        # Extract image URL from result
        # Note: Adjust based on actual FIBO API response structure
        image_url = result.get("result", {}).get("url") or result.get("url")
        
        if not image_url:
            raise ValueError("No image URL in API response")
        
        # Update session with success
        sessions[session_id]["status"] = GenerationStatus.COMPLETED
        sessions[session_id]["image_url"] = image_url
        
        logger.info(f"Generation completed successfully for session {session_id}")
        logger.info(f"Image URL: {image_url}")
        
    except Exception as e:
        logger.error(f"Generation failed for session {session_id}: {e}")
        sessions[session_id]["status"] = GenerationStatus.FAILED
        sessions[session_id]["error"] = str(e)


async def process_refinement(
    session_id: UUID,
    original_session_id: UUID,
    feedback: str
):
    """
    Background task to process image refinement
    
    Phase 2: Agentic refinement
    """
    try:
        logger.info(f"Processing refinement for session {session_id}")
        
        # Update status
        sessions[session_id]["status"] = GenerationStatus.PROCESSING
        
        # Get original workflow
        original_workflow = sessions[original_session_id]["workflow"]
        
        # Phase 2: Use agentic engine to refine
        logger.info("Phase 2: Refining with agentic engine...")
        agentic_engine = get_agentic_engine()
        refined_workflow = await agentic_engine.refine(
            session_id=str(session_id),
            current_workflow=original_workflow,
            feedback=feedback
        )
        
        sessions[session_id]["workflow"] = refined_workflow
        
        # Generate refined schema
        logger.info("Phase 2: Generating refined FIBO schema...")
        fibo_schema = workflow_generator.generate_platform_schema(refined_workflow)
        
        # Call Bria FIBO API with refined parameters
        logger.info("Phase 2: Calling Bria FIBO API with refinements...")
        bria_client = get_bria_client()
        result = await bria_client.generate_image(fibo_schema, sync=True)
        
        # Extract image URL
        image_url = result.get("result", {}).get("url") or result.get("url")
        
        if not image_url:
            raise ValueError("No image URL in API response")
        
        # Update session with success
        sessions[session_id]["status"] = GenerationStatus.COMPLETED
        sessions[session_id]["image_url"] = image_url
        
        logger.info(f"Refinement completed successfully for session {session_id}")
        logger.info(f"Image URL: {image_url}")
        
    except Exception as e:
        logger.error(f"Refinement failed for session {session_id}: {e}")
        sessions[session_id]["status"] = GenerationStatus.FAILED
        sessions[session_id]["error"] = str(e)
