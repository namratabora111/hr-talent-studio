import { Confidence, EvidenceRef, PromptVersionRef } from './common.models';
import { Scorecard } from './jd.models';

export interface CandidateInput {
  candidate_id: string;
  display_name: string;
  cv_text: string;
}

export interface ScreeningRunRequest {
  workflow_id: string;
  jd_markdown: string;
  scorecard?: Scorecard;
  candidates: CandidateInput[];
}

export type ScreeningJobStatus = 'queued' | 'running' | 'completed' | 'failed' | 'partial';

export interface CandidateAssessment {
  candidate_id: string;
  candidate_name: string;
  overall_fit_score: number;
  recommendation: 'advance' | 'hold' | 'decline';
  one_line_summary: string;
  strengths: string[];
  gaps: string[];
  risks_or_context: Record<string, unknown>[];
  confidence: Confidence;
  evidence: EvidenceRef[];
}

export interface ShortlistBiasReview {
  summary: string;
  fairness_flags: string[];
  recommendations: string[];
}

export interface CandidateError {
  candidate_id: string;
  error_code: string;
  message: string;
}

export interface ScreeningJobResult {
  assessments: CandidateAssessment[];
  bias_review?: ShortlistBiasReview;
  errors: CandidateError[];
}

export interface ScreeningJobAcceptedResponse {
  job_id: string;
  workflow_id: string;
  status: ScreeningJobStatus;
  accepted_at: string;
  candidates_total: number;
}

export interface ScreeningJobStatusResponse {
  job_id: string;
  workflow_id: string;
  status: ScreeningJobStatus;
  candidates_total: number;
  candidates_completed: number;
  started_at?: string;
  finished_at?: string;
  result?: ScreeningJobResult;
  prompt_version?: PromptVersionRef;
}
