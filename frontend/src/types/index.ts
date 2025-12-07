/**
 * TypeScript type definitions
 */

export enum GenerationStatus {
  PENDING = 'pending',
  PROCESSING = 'processing',
  COMPLETED = 'completed',
  FAILED = 'failed',
}

export enum CameraAngle {
  TOP_DOWN = 'top-down',
  EYE_LEVEL = 'eye-level',
  LOW_ANGLE = 'low-angle',
  HIGH_ANGLE = 'high-angle',
  AERIAL = 'aerial',
  DUTCH_ANGLE = 'dutch-angle',
}

export enum LightingType {
  WARM = 'warm',
  COOL = 'cool',
  DRAMATIC = 'dramatic',
  SOFT = 'soft',
  NATURAL = 'natural',
  STUDIO = 'studio',
  GOLDEN_HOUR = 'golden-hour',
}

export interface CameraControl {
  angle?: CameraAngle;
  distance?: string;
}

export interface Lighting {
  type?: LightingType;
  direction?: string;
  intensity: number;
}

export interface Style {
  artistic_style?: string;
  mood?: string;
}

export interface WorkflowParameters {
  prompt: string;
  camera_control: CameraControl;
  lighting: Lighting;
  style: Style;
  negative_prompt?: string;
  seed?: number;
}

export interface WorkflowMetadata {
  created_at: string;
  user_intent: string;
  iteration_number: number;
}

export interface Workflow {
  workflow_id: string;
  version: string;
  metadata: WorkflowMetadata;
  parameters: WorkflowParameters;
}

export interface GenerationResult {
  session_id: string;
  status: GenerationStatus;
  image_url?: string;
  workflow?: Workflow;
  iteration_number: number;
  created_at: string;
  error_message?: string;
}

export interface GenerateRequest {
  prompt: string;
  user_id?: string;
}

export interface RefineRequest {
  session_id: string;
  feedback: string;
}

export interface IterationHistory {
  iteration: number;
  feedback: string;
  workflow_id: string;
  parameters: WorkflowParameters;
}

export interface WorkflowResponse {
  workflow: Workflow;
  iterations: IterationHistory[];
  total_iterations: number;
}
