"""
Workflow Generator Service - Strategy Pattern
Generates JSON workflows for different platforms (FIBO, ComfyUI, etc.)
"""
from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
from uuid import uuid4
from datetime import datetime
from loguru import logger

from app.schemas.models import (
    Workflow, WorkflowParameters, WorkflowMetadata,
    ParsedIntent, CameraControl, Lighting, ColorPalette, Style
)


class WorkflowStrategy(ABC):
    """Base strategy for workflow generation"""
    
    @abstractmethod
    def generate_schema(self, params: WorkflowParameters) -> Dict[str, Any]:
        """Generate platform-specific workflow JSON"""
        pass
    
    @abstractmethod
    def get_platform_name(self) -> str:
        """Get platform name"""
        pass


class FIBOWorkflowStrategy(WorkflowStrategy):
    """Generate Bria FIBO compatible workflow JSON"""
    
    def get_platform_name(self) -> str:
        return "Bria FIBO"
    
    def generate_schema(self, params: WorkflowParameters) -> Dict[str, Any]:
        """
        Generate FIBO API compatible JSON schema
        
        FIBO API expects:
        {
            "prompt": "string",
            "negative_prompt": "string (optional)",
            "num_results": int,
            "sync": bool,
            // Control parameters
        }
        """
        
        # Build enhanced prompt with control parameters
        enhanced_prompt = self._build_enhanced_prompt(params)
        
        schema = {
            "prompt": enhanced_prompt,
            "num_results": 1,
            "sync": True,
        }
        
        # Add optional parameters
        if params.negative_prompt:
            schema["negative_prompt"] = params.negative_prompt
        
        if params.seed:
            schema["seed"] = params.seed
        
        # Add control metadata (for reference, not API params)
        schema["_metadata"] = {
            "camera_angle": params.camera_control.angle,
            "camera_distance": params.camera_control.distance,
            "lighting_type": params.lighting.type,
            "lighting_direction": params.lighting.direction,
            "lighting_intensity": params.lighting.intensity,
            "style": params.style.artistic_style,
            "mood": params.style.mood,
        }
        
        logger.debug(f"Generated FIBO schema: {schema}")
        return schema
    
    def _build_enhanced_prompt(self, params: WorkflowParameters) -> str:
        """Build enhanced prompt with control parameters embedded"""
        
        parts = [params.prompt]
        
        # Add camera controls
        if params.camera_control.angle:
            parts.append(f"{params.camera_control.angle} camera angle")
        if params.camera_control.distance:
            parts.append(f"{params.camera_control.distance} shot")
        
        # Add lighting
        if params.lighting.type:
            parts.append(f"{params.lighting.type} lighting")
        if params.lighting.direction:
            parts.append(f"lit from {params.lighting.direction}")
        
        # Add style
        if params.style.artistic_style:
            parts.append(f"{params.style.artistic_style} style")
        if params.style.mood:
            parts.append(f"{params.style.mood} mood")
        
        # Add color palette
        if params.color_palette.mood:
            parts.append(f"{params.color_palette.mood} color palette")
        
        enhanced = ", ".join(parts)
        logger.debug(f"Enhanced prompt: {enhanced}")
        
        return enhanced


class ComfyUIWorkflowStrategy(WorkflowStrategy):
    """Generate ComfyUI compatible workflow JSON"""
    
    def get_platform_name(self) -> str:
        return "ComfyUI"
    
    def generate_schema(self, params: WorkflowParameters) -> Dict[str, Any]:
        """
        Generate ComfyUI workflow JSON
        ComfyUI uses node-based workflow structure
        """
        
        workflow = {
            "nodes": [],
            "links": [],
            "version": "1.0"
        }
        
        # Add text prompt node
        workflow["nodes"].append({
            "id": 1,
            "type": "CLIPTextEncode",
            "pos": [0, 0],
            "size": [400, 200],
            "properties": {},
            "widgets_values": [params.prompt]
        })
        
        # Add control nodes based on parameters
        node_id = 2
        
        # Camera control node
        if params.camera_control:
            workflow["nodes"].append({
                "id": node_id,
                "type": "CameraControl",
                "pos": [0, 250],
                "properties": {
                    "angle": params.camera_control.angle,
                    "distance": params.camera_control.distance
                }
            })
            node_id += 1
        
        # Lighting control node
        if params.lighting:
            workflow["nodes"].append({
                "id": node_id,
                "type": "LightingControl",
                "properties": {
                    "type": params.lighting.type,
                    "direction": params.lighting.direction,
                    "intensity": params.lighting.intensity
                }
            })
            node_id += 1
        
        logger.debug(f"Generated ComfyUI workflow with {len(workflow['nodes'])} nodes")
        return workflow


class WorkflowGeneratorService:
    """
    Main Workflow Generator Service
    Uses Strategy Pattern to support multiple platforms
    """
    
    def __init__(self, strategy: Optional[WorkflowStrategy] = None):
        self._strategy = strategy or FIBOWorkflowStrategy()
        logger.info(f"WorkflowGeneratorService initialized with {self._strategy.get_platform_name()} strategy")
    
    def set_strategy(self, strategy: WorkflowStrategy):
        """Change the workflow generation strategy"""
        self._strategy = strategy
        logger.info(f"Strategy changed to: {strategy.get_platform_name()}")
    
    def generate_workflow(
        self, 
        intent: ParsedIntent, 
        user_intent: str,
        iteration_number: int = 1
    ) -> Workflow:
        """
        Generate complete workflow from parsed intent
        
        Args:
            intent: Parsed design intent
            user_intent: Original user request
            iteration_number: Current iteration number
        
        Returns:
            Complete Workflow object
        """
        logger.info(f"Generating workflow for iteration {iteration_number}")
        
        # Build workflow parameters from intent
        params = self._build_parameters(intent)
        
        # Create metadata
        metadata = WorkflowMetadata(
            user_intent=user_intent,
            iteration_number=iteration_number
        )
        
        # Create workflow
        workflow = Workflow(
            workflow_id=uuid4(),
            metadata=metadata,
            parameters=params
        )
        
        logger.info(f"Workflow generated: {workflow.workflow_id}")
        return workflow
    
    def _build_parameters(self, intent: ParsedIntent) -> WorkflowParameters:
        """Build WorkflowParameters from ParsedIntent"""
        
        # Camera control
        camera_control = CameraControl(
            angle=intent.camera_angle,
            distance=intent.camera_distance
        )
        
        # Lighting
        lighting = Lighting(
            type=intent.lighting_type,
            direction=intent.lighting_direction,
            intensity=0.7  # Default
        )
        
        # Color palette
        color_palette = ColorPalette()
        if intent.color_palette:
            color_palette = ColorPalette(**intent.color_palette)
        
        # Style
        style = Style(
            artistic_style=intent.style,
            mood=intent.mood or "professional"
        )
        
        params = WorkflowParameters(
            prompt=intent.subject,
            camera_control=camera_control,
            lighting=lighting,
            color_palette=color_palette,
            style=style
        )
        
        return params
    
    def generate_platform_schema(self, workflow: Workflow) -> Dict[str, Any]:
        """Generate platform-specific JSON schema"""
        return self._strategy.generate_schema(workflow.parameters)
    
    def refine_workflow(
        self,
        original_workflow: Workflow,
        adjustments: Dict[str, Any],
        iteration_number: int
    ) -> Workflow:
        """
        Create refined workflow with adjustments
        
        Args:
            original_workflow: Original workflow to refine
            adjustments: Parameter adjustments from feedback
            iteration_number: New iteration number
        
        Returns:
            New refined Workflow
        """
        logger.info(f"Refining workflow with adjustments: {adjustments}")
        
        # Clone parameters
        params_dict = original_workflow.parameters.model_dump()
        
        # Apply adjustments
        for key, value in adjustments.items():
            if "." in key:
                # Handle nested keys like "lighting.intensity"
                parts = key.split(".")
                current = params_dict
                for part in parts[:-1]:
                    current = current[part]
                current[parts[-1]] = value
            else:
                params_dict[key] = value
        
        # Create new parameters
        new_params = WorkflowParameters(**params_dict)
        
        # Create new workflow
        refined_workflow = Workflow(
            workflow_id=uuid4(),
            version=original_workflow.version,
            metadata=WorkflowMetadata(
                user_intent=original_workflow.metadata.user_intent,
                iteration_number=iteration_number
            ),
            parameters=new_params
        )
        
        logger.info(f"Refined workflow created: {refined_workflow.workflow_id}")
        return refined_workflow


# Factory function
def create_workflow_generator(platform: str = "fibo") -> WorkflowGeneratorService:
    """
    Factory function to create workflow generator with appropriate strategy
    
    Args:
        platform: Target platform ('fibo' or 'comfyui')
    
    Returns:
        Configured WorkflowGeneratorService
    """
    strategies = {
        "fibo": FIBOWorkflowStrategy(),
        "comfyui": ComfyUIWorkflowStrategy()
    }
    
    strategy = strategies.get(platform.lower(), FIBOWorkflowStrategy())
    return WorkflowGeneratorService(strategy)
