import { ActionType, ActorRef, Stage, StageStatus } from './common.models';

export interface WorkflowActionRequest {
  action: ActionType;
  stage: Stage;
  reason?: string;
  payload?: Record<string, unknown>;
}

export interface WorkflowActionResponse {
  event_id: string;
  workflow_id: string;
  stage: Stage;
  action: ActionType;
  actor: ActorRef;
  reason?: string;
  created_at: string;
}

export interface WorkflowTimelineEvent {
  event_id: string;
  stage: Stage;
  action: ActionType;
  actor: ActorRef;
  reason?: string;
  instruction?: string;
  output_version?: number;
  created_at: string;
}

export interface WorkflowStageState {
  stage: Stage;
  status: StageStatus;
  current_output_version: number | null;
  last_action?: ActionType;
  last_actor?: ActorRef;
  updated_at?: string;
}

export interface WorkflowState {
  workflow_id: string;
  requisition_id?: string;
  role_title?: string;
  created_at: string;
  stages: WorkflowStageState[];
}
