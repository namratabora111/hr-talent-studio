import { Confidence } from './common.models';

export interface BuddyMatch {
  name: string;
  role: string;
  rationale: string;
}

export interface MilestoneBlock {
  title: string;
  objectives: string[];
  success_metrics: string[];
}

export interface DayOneItem {
  time_block: string;
  activity: string;
  owner?: string;
}

export interface OnboardingPlan {
  buddy_match: BuddyMatch;
  welcome_email: string;
  plan_30: MilestoneBlock;
  plan_60: MilestoneBlock;
  plan_90: MilestoneBlock;
  day_one_schedule: DayOneItem[];
  confidence: Confidence;
}

export interface OnboardingGenerateRequest {
  workflow_id: string;
  candidate_id: string;
  start_date: string;
}

export interface OnboardingGenerateResponse {
  output_id: string;
  workflow_id: string;
  output: OnboardingPlan;
}
