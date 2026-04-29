import { Confidence } from './common.models';

export interface InterviewQuestion {
  id: string;
  type: 'behavioural' | 'technical' | 'situational';
  question: string;
  rationale: string;
  competency: string;
  follow_ups: string[];
}

export interface InterviewKit {
  questions: InterviewQuestion[];
  scoring_guide: string;
  estimated_duration_mins: number;
  confidence: Confidence;
}

export interface InterviewKitGenerateRequest {
  workflow_id: string;
  candidate_id?: string;
  mode: 'full' | 'regenerate_one';
  question_index?: number;
}

export interface InterviewKitGenerateResponse {
  output_id: string;
  workflow_id: string;
  output: InterviewKit;
}
