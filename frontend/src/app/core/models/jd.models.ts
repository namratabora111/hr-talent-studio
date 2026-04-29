import { Confidence, EvidenceRef, PromptVersionRef } from './common.models';

export interface ScorecardItem {
  label: string;
  weight: number;
  rationale?: string;
}

export interface Scorecard {
  must_have: ScorecardItem[];
  nice_to_have: ScorecardItem[];
}

export type BiasFlagSeverity = 'info' | 'warn' | 'block';

export interface BiasFlag {
  severity: BiasFlagSeverity;
  message: string;
  excerpt?: string;
}

export interface JdOptimizeRequest {
  workflow_id?: string;
  role_title?: string;
  rough_jd: string;
}

export interface JdOptimizeOutput {
  polished_jd_markdown: string;
  summary_of_changes: string[];
  bias_flags: BiasFlag[];
  scorecard: Scorecard;
  confidence: Confidence;
  evidence: EvidenceRef[];
}

export interface JdOptimizeResponse {
  workflow_id: string;
  output_id: string;
  version: number;
  output: JdOptimizeOutput;
  prompt_version: PromptVersionRef;
}
