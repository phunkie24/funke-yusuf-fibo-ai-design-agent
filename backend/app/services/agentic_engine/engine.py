"""
Agentic Refinement Engine - Template Method Pattern
Autonomously refines images based on user feedback
"""
from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional
import json
from anthropic import Anthropic
from loguru import logger

from app.core.config import settings
from app.schemas.models import FeedbackAnalysis, Workflow, WorkflowParameters


class AgenticIterator(ABC):
    """
    Base class for agentic iteration - Template Method Pattern
    Defines the skeleton of refinement algorithm
    """
    
    def iterate(
        self,
        current_workflow: Workflow,
        feedback: str,
        iteration_history: List[Dict[str, Any]]
    ) -> Workflow:
        """
        Template method for iteration refinement
        
        Args:
            current_workflow: Current workflow
            feedback: User feedback
            iteration_history: History of previous iterations
        
        Returns:
            Refined workflow
        """
        logger.info(f"Starting iteration refinement - Feedback: {feedback[:100]}...")
        
        # Step 1: Analyze feedback
        analysis = self.analyze_feedback(feedback, current_workflow, iteration_history)
        
        # Step 2: Calculate adjustments
        adjustments = self.calculate_adjustments(analysis, current_workflow)
        
        # Step 3: Apply adjustments
        new_params = self.apply_adjustments(current_workflow.parameters, adjustments)
        
        # Step 4: Validate parameters
        validated_params = self.validate_params(new_params)
        
        # Step 5: Create new workflow
        refined_workflow = self.create_refined_workflow(
            current_workflow,
            validated_params,
            analysis
        )
        
        logger.info(f"Iteration refinement complete - New workflow: {refined_workflow.workflow_id}")
        return refined_workflow
    
    @abstractmethod
    def analyze_feedback(
        self,
        feedback: str,
        current_workflow: Workflow,
        iteration_history: List[Dict[str, Any]]
    ) -> FeedbackAnalysis:
        """Analyze user feedback to understand requested changes"""
        pass
    
    @abstractmethod
    def calculate_adjustments(
        self,
        analysis: FeedbackAnalysis,
        current_workflow: Workflow
    ) -> Dict[str, Any]:
        """Calculate parameter adjustments based on analysis"""
        pass
    
    def apply_adjustments(
        self,
        params: WorkflowParameters,
        adjustments: Dict[str, Any]
    ) -> WorkflowParameters:
        """
        Apply adjustments to parameters (default implementation)
        
        Args:
            params: Current parameters
            adjustments: Adjustments to apply
        
        Returns:
            New WorkflowParameters
        """
        params_dict = params.model_dump()
        
        # Apply adjustments with nested key support
        for key, value in adjustments.items():
            if "." in key:
                # Handle nested keys like "lighting.intensity"
                parts = key.split(".")
                current = params_dict
                for part in parts[:-1]:
                    if part not in current:
                        current[part] = {}
                    current = current[part]
                current[parts[-1]] = value
            else:
                params_dict[key] = value
        
        return WorkflowParameters(**params_dict)
    
    def validate_params(self, params: WorkflowParameters) -> WorkflowParameters:
        """
        Validate parameters against constraints
        
        Args:
            params: Parameters to validate
        
        Returns:
            Validated parameters
        """
        # Ensure intensity is in valid range
        if params.lighting.intensity < 0:
            params.lighting.intensity = 0.0
        elif params.lighting.intensity > 1:
            params.lighting.intensity = 1.0
        
        logger.debug("Parameters validated")
        return params
    
    def create_refined_workflow(
        self,
        original_workflow: Workflow,
        new_params: WorkflowParameters,
        analysis: FeedbackAnalysis
    ) -> Workflow:
        """Create new refined workflow"""
        from uuid import uuid4
        from app.schemas.models import WorkflowMetadata
        
        new_workflow = Workflow(
            workflow_id=uuid4(),
            version=original_workflow.version,
            metadata=WorkflowMetadata(
                user_intent=original_workflow.metadata.user_intent,
                iteration_number=original_workflow.metadata.iteration_number + 1
            ),
            parameters=new_params
        )
        
        return new_workflow


class LLMAgenticIterator(AgenticIterator):
    """LLM-powered agentic iterator using Claude"""
    
    def __init__(self):
        self.client = Anthropic(api_key=settings.anthropic_api_key)
        logger.info("LLMAgenticIterator initialized")
    
    def analyze_feedback(
        self,
        feedback: str,
        current_workflow: Workflow,
        iteration_history: List[Dict[str, Any]]
    ) -> FeedbackAnalysis:
        """
        Use LLM to analyze feedback and understand intent
        
        Args:
            feedback: User's feedback text
            current_workflow: Current workflow state
            iteration_history: Previous iterations
        
        Returns:
            FeedbackAnalysis with structured insights
        """
        logger.info("Analyzing feedback with LLM")
        
        system_prompt = """You are an expert at analyzing user feedback on generated images.
Analyze the feedback and current parameters to understand what changes are needed.

Return JSON with this structure:
{
  "sentiment": "positive | negative | neutral",
  "requested_changes": {
    "parameter_name": "new_value or adjustment",
    ...
  },
  "priority_areas": ["area1", "area2"],
  "confidence": 0.0-1.0
}

Common feedback patterns:
- "brighter" / "darker" → adjust lighting.intensity
- "warmer" / "cooler" → change lighting.type
- "closer" / "further" → adjust camera_control.distance
- "different angle" → change camera_control.angle
- "more dramatic" → lighting.type = "dramatic"
- "softer" → lighting.type = "soft"
"""

        current_params = current_workflow.parameters.model_dump()
        
        user_message = f"""Current parameters:
{json.dumps(current_params, indent=2)}

User feedback: "{feedback}"

Analyze this feedback and suggest parameter adjustments."""

        try:
            message = self.client.messages.create(
                model=settings.llm_model,
                max_tokens=1024,
                temperature=0.3,
                system=system_prompt,
                messages=[
                    {"role": "user", "content": user_message}
                ]
            )
            
            response_text = message.content[0].text
            
            # Extract JSON
            if "```json" in response_text:
                response_text = response_text.split("```json")[1].split("```")[0]
            elif "```" in response_text:
                response_text = response_text.split("```")[1].split("```")[0]
            
            analysis_dict = json.loads(response_text.strip())
            
            analysis = FeedbackAnalysis(**analysis_dict)
            logger.info(f"Feedback analyzed - Sentiment: {analysis.sentiment}, Confidence: {analysis.confidence}")
            
            return analysis
            
        except Exception as e:
            logger.error(f"LLM feedback analysis failed: {e}")
            # Fallback to rule-based analysis
            return self._fallback_analysis(feedback)
    
    def calculate_adjustments(
        self,
        analysis: FeedbackAnalysis,
        current_workflow: Workflow
    ) -> Dict[str, Any]:
        """
        Calculate specific parameter adjustments
        
        Args:
            analysis: Feedback analysis
            current_workflow: Current workflow
        
        Returns:
            Dictionary of parameter adjustments
        """
        adjustments = {}
        
        # Direct adjustments from analysis
        for param, value in analysis.requested_changes.items():
            adjustments[param] = value
        
        # Apply smart adjustments based on sentiment
        current_params = current_workflow.parameters
        
        if "lighting" in analysis.priority_areas:
            if "brighter" in analysis.requested_changes or analysis.sentiment == "negative":
                current_intensity = current_params.lighting.intensity
                adjustments["lighting.intensity"] = min(1.0, current_intensity + 0.2)
        
        logger.info(f"Calculated adjustments: {adjustments}")
        return adjustments
    
    def _fallback_analysis(self, feedback: str) -> FeedbackAnalysis:
        """Fallback rule-based analysis if LLM fails"""
        feedback_lower = feedback.lower()
        
        sentiment = "neutral"
        if any(word in feedback_lower for word in ["good", "great", "better", "nice"]):
            sentiment = "positive"
        elif any(word in feedback_lower for word in ["bad", "worse", "poor", "not good"]):
            sentiment = "negative"
        
        requested_changes = {}
        priority_areas = []
        
        # Simple keyword matching
        if "brighter" in feedback_lower or "bright" in feedback_lower:
            requested_changes["lighting.intensity"] = 0.9
            priority_areas.append("lighting")
        
        if "darker" in feedback_lower or "dark" in feedback_lower:
            requested_changes["lighting.intensity"] = 0.4
            priority_areas.append("lighting")
        
        if "closer" in feedback_lower or "zoom" in feedback_lower:
            requested_changes["camera_control.distance"] = "close-up"
            priority_areas.append("camera")
        
        if "warmer" in feedback_lower:
            requested_changes["lighting.type"] = "warm"
            priority_areas.append("lighting")
        
        return FeedbackAnalysis(
            sentiment=sentiment,
            requested_changes=requested_changes,
            priority_areas=priority_areas,
            confidence=0.6
        )


class AgenticRefinementEngine:
    """
    Main Agentic Refinement Engine
    Manages the iterative refinement process
    """
    
    def __init__(self, iterator: Optional[AgenticIterator] = None):
        self.iterator = iterator or LLMAgenticIterator()
        self.iteration_histories: Dict[str, List[Dict[str, Any]]] = {}
        
        logger.info("AgenticRefinementEngine initialized")
    
    async def refine(
        self,
        session_id: str,
        current_workflow: Workflow,
        feedback: str
    ) -> Workflow:
        """
        Refine workflow based on feedback
        
        Args:
            session_id: Session identifier
            current_workflow: Current workflow
            feedback: User feedback
        
        Returns:
            Refined workflow
        """
        # Get or create iteration history
        if session_id not in self.iteration_histories:
            self.iteration_histories[session_id] = []
        
        history = self.iteration_histories[session_id]
        
        # Check iteration limit
        if len(history) >= settings.max_iterations:
            logger.warning(f"Max iterations ({settings.max_iterations}) reached for session {session_id}")
            raise ValueError("Maximum iteration limit reached")
        
        # Perform refinement
        refined_workflow = self.iterator.iterate(
            current_workflow=current_workflow,
            feedback=feedback,
            iteration_history=history
        )
        
        # Record iteration
        history.append({
            "iteration": len(history) + 1,
            "feedback": feedback,
            "workflow_id": str(refined_workflow.workflow_id),
            "parameters": refined_workflow.parameters.model_dump()
        })
        
        logger.info(f"Refinement complete - Iteration {len(history)} for session {session_id}")
        
        return refined_workflow
    
    def get_iteration_history(self, session_id: str) -> List[Dict[str, Any]]:
        """Get iteration history for a session"""
        return self.iteration_histories.get(session_id, [])
    
    def clear_history(self, session_id: str):
        """Clear iteration history for a session"""
        if session_id in self.iteration_histories:
            del self.iteration_histories[session_id]
            logger.info(f"Cleared history for session {session_id}")


# Singleton instance
_engine_instance: Optional[AgenticRefinementEngine] = None


def get_agentic_engine() -> AgenticRefinementEngine:
    """Get singleton agentic engine instance"""
    global _engine_instance
    
    if _engine_instance is None:
        _engine_instance = AgenticRefinementEngine()
    
    return _engine_instance
