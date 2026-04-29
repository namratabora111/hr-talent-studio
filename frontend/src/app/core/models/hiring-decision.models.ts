import { Confidence, EvidenceRef } from './common.models';

export type DecisionRecommendation = 'hire' | 'hire_with_conditions' | 'no_hire';

export interface CriterionAssessment {
  criterion: string;
  rating: 'below_bar' | 'at_bar' | 'above_bar';
  reasoning: string;
  evidence: EvidenceRef[];
}

export interface PanelBiasFlag {
  severity: 'info' | 'warn' | 'block';
  message: string;
  excerpt?: string;
}

export interface HiringDecisionOutput {
  recommendation: DecisionRecommendation;
  rationale_summary: string;
  criterion_assessments: CriterionAssessment[];
  panel_bias_flags: PanelBiasFlag[];
  confidence: Confidence;
  offer_email_draft?: string;
  decline_email_draft?: string;
}

export interface HiringDecisionSynthesizeRequest {
  workflow_id: string;
  candidate_id: string;
  panel_notes: string;
}

export interface HiringDecisionSynthesizeResponse {
  output_id: string;
  workflow_id: string;
  output: HiringDecisionOutput;
}
