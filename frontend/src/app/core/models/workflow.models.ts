import { ActionType, ActorRef, PromptVersionRef, Stage, StageStatus } from './common.models';

export interface StageOutputRef {
  output_id: string;
  version: number;
  created_at: string;
}

export interface StageState {
  stage: Stage;
  status: StageStatus;
  current_output: StageOutputRef | null;
  last_action_at?: string;
  pending_required_actions: string[];
}

export interface WorkflowSummary {
  workflow_id: string;
  role_title?: string;
  requisition_id?: string;
  candidate_id?: string;
  created_at: string;
  updated_at: string;
}

export interface WorkflowState {
  workflow: WorkflowSummary;
  stages: StageState[];
  open_screening_job_id?: string;
}

export interface TimelineEntry {
  event_id: string;
  workflow_id: string;
  stage: Stage;
  action_type: ActionType | null;
  actor: ActorRef | null;
  summary: string;
  reason?: string;
  before_snapshot?: Record<string, unknown>;
  after_snapshot?: Record<string, unknown>;
  prompt_version?: PromptVersionRef;
  created_at: string;
}

export interface WorkflowTimelineResponse {
  workflow_id: string;
  events: TimelineEntry[];
}

export interface WorkflowActionRequest {
  stage: Stage;
  action: ActionType;
  target_output_id?: string;
  reason?: string;
  edited_payload?: Record<string, unknown>;
  instruction?: string;
  idempotency_key?: string;
}

export interface WorkflowActionResponse {
  workflow_id: string;
  event: TimelineEntry;
  new_state: StageState;
}

export interface WorkflowCreateRequest {
  role_title?: string;
  requisition_id?: string;
  candidate_id?: string;
}

export interface WorkflowListResponse {
  items: WorkflowSummary[];
  total: number;
  page: number;
  page_size: number;
}

export interface MeResponse {
  actor_id: string;
  actor_role: string;
  display_name: string;
}
