export type Stage =
  | 'jd_optimize'
  | 'screening'
  | 'interview_kit'
  | 'hiring_decision'
  | 'onboarding';

export type StageStatus =
  | 'pending'
  | 'running'
  | 'awaiting_decision'
  | 'approved'
  | 'rejected'
  | 'regenerating'
  | 'done';

export type ActionType = 'approve' | 'edit' | 'reject' | 'regenerate' | 'override';

export type ActorRole = 'recruiter' | 'hiring_manager' | 'admin' | 'auditor';

export type ConfidenceLevel = 'low' | 'medium' | 'high';

export interface Confidence {
  score: number;
  level: ConfidenceLevel;
  rationale?: string;
}

export interface EvidenceRef {
  source: string;
  locator?: string;
  snippet?: string;
}

export interface ActorRef {
  actor_id: string;
  actor_role: ActorRole;
}

export interface PromptVersionRef {
  name: string;
  version: string;
  sha256?: string;
}

export interface ErrorResponse {
  code: string;
  message: string;
  details?: Record<string, unknown>;
}
