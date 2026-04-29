import { computed, inject, Injectable, signal } from '@angular/core';
import { interval, Subscription } from 'rxjs';
import { switchMap, takeWhile } from 'rxjs/operators';
import { ScreeningApiService } from '../../core/services/screening-api.service';
import { WorkflowApiService } from '../../core/services/workflow-api.service';
import {
  CandidateAssessment,
  CandidateInput,
  ScreeningJobStatus,
  ScreeningJobStatusResponse,
} from '../../core/models/screening.models';
import { ActionType, EvidenceRef, Stage } from '../../core/models/common.models';
import { WorkflowTimelineEvent } from '../../core/models/workflow.models';

export type ScreeningPhase = 'idle' | 'submitting' | 'polling' | 'completed' | 'failed';

@Injectable()
export class ScreeningStore {
  private readonly screeningApi = inject(ScreeningApiService);
  private readonly workflowApi = inject(WorkflowApiService);
  private pollSub?: Subscription;

  private readonly _phase = signal<ScreeningPhase>('idle');
  private readonly _workflowId = signal('');
  private readonly _jobId = signal('');
  private readonly _jobStatus = signal<ScreeningJobStatusResponse | null>(null);
  private readonly _errorMessage = signal('');
  private readonly _timeline = signal<WorkflowTimelineEvent[]>([]);
  private readonly _jdMarkdown = signal('');
  private readonly _candidates = signal<CandidateInput[]>([]);
  private readonly _decisionMap = signal<Record<string, ActionType>>({});

  readonly phase = this._phase.asReadonly();
  readonly jobStatus = this._jobStatus.asReadonly();
  readonly errorMessage = this._errorMessage.asReadonly();
  readonly timeline = this._timeline.asReadonly();
  readonly jdMarkdown = this._jdMarkdown.asReadonly();
  readonly candidates = this._candidates.asReadonly();
  readonly decisionMap = this._decisionMap.asReadonly();

  readonly assessments = computed(
    () => this._jobStatus()?.result?.assessments ?? [],
  );
  readonly biasReview = computed(() => this._jobStatus()?.result?.bias_review ?? null);
  readonly progress = computed(() => {
    const s = this._jobStatus();
    if (!s || !s.candidates_total) return 0;
    return Math.round((s.candidates_completed / s.candidates_total) * 100);
  });
  readonly evidence = computed((): EvidenceRef[] =>
    this.assessments().flatMap(a => a.evidence ?? []),
  );
  readonly isPolling = computed(() => this._phase() === 'polling' || this._phase() === 'submitting');

  setWorkflowId(id: string): void {
    this._workflowId.set(id);
    this.loadTimeline(id);
  }

  setJdMarkdown(text: string): void {
    this._jdMarkdown.set(text);
  }

  setCandidates(candidates: CandidateInput[]): void {
    this._candidates.set(candidates);
  }

  runScreening(): void {
    const wfId = this._workflowId();
    const jd = this._jdMarkdown();
    const candidates = this._candidates();
    if (!wfId || !jd.trim() || !candidates.length) return;

    this._phase.set('submitting');
    this._errorMessage.set('');

    this.screeningApi.run({ workflow_id: wfId, jd_markdown: jd, candidates }).subscribe({
      next: accepted => {
        this._jobId.set(accepted.job_id);
        this._phase.set('polling');
        this.startPolling(accepted.job_id);
      },
      error: err => {
        this._errorMessage.set(err?.error?.message ?? 'Failed to start screening job.');
        this._phase.set('failed');
      },
    });
  }

  setCandidateDecision(candidateId: string, action: ActionType): void {
    this._decisionMap.update(m => ({ ...m, [candidateId]: action }));
  }

  postStageAction(action: ActionType, reason?: string): void {
    const wfId = this._workflowId();
    if (!wfId) return;
    const stage: Stage = 'screening';
    this.workflowApi.postAction(wfId, { action, stage, reason }).subscribe({
      next: event => {
        const te: WorkflowTimelineEvent = {
          event_id: event.event_id, stage: event.stage, action: event.action,
          actor: event.actor, reason: event.reason, created_at: event.created_at,
        };
        this._timeline.update(t => [te, ...t]);
      },
      error: () => {},
    });
  }

  private startPolling(jobId: string): void {
    this.pollSub?.unsubscribe();
    this.pollSub = interval(3000).pipe(
      switchMap(() => this.screeningApi.getJobStatus(jobId)),
      takeWhile(
        (resp): boolean => !['completed', 'failed', 'partial'].includes(resp.status),
        true,
      ),
    ).subscribe({
      next: resp => {
        this._jobStatus.set(resp);
        if (['completed', 'partial', 'failed'].includes(resp.status)) {
          this._phase.set(resp.status === 'failed' ? 'failed' : 'completed');
        }
      },
      error: err => {
        this._errorMessage.set(err?.error?.message ?? 'Polling failed.');
        this._phase.set('failed');
      },
    });
  }

  private loadTimeline(workflowId: string): void {
    this.workflowApi.getTimeline(workflowId).subscribe({
      next: events => this._timeline.set(events),
      error: () => {},
    });
  }
}
