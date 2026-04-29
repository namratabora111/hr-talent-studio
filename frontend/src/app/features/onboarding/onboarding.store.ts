import { computed, inject, Injectable, signal } from '@angular/core';
import { OnboardingApiService } from '../../core/services/onboarding-api.service';
import { WorkflowApiService } from '../../core/services/workflow-api.service';
import { OnboardingGenerateResponse } from '../../core/models/onboarding.models';
import { ActionType, EvidenceRef, Stage } from '../../core/models/common.models';
import { TimelineEntry } from '../../core/models/workflow.models';

export type OnboardingPhase = 'idle' | 'running' | 'awaiting_decision' | 'approved' | 'error';

@Injectable()
export class OnboardingStore {
  private readonly onboardingApi = inject(OnboardingApiService);
  private readonly workflowApi = inject(WorkflowApiService);

  private readonly _phase = signal<OnboardingPhase>('idle');
  private readonly _workflowId = signal('');
  private readonly _candidateId = signal('');
  private readonly _startDate = signal('');
  private readonly _response = signal<OnboardingGenerateResponse | null>(null);
  private readonly _errorMessage = signal('');
  private readonly _timeline = signal<TimelineEntry[]>([]);

  readonly phase = this._phase.asReadonly();
  readonly startDate = this._startDate.asReadonly();
  readonly response = this._response.asReadonly();
  readonly errorMessage = this._errorMessage.asReadonly();
  readonly timeline = this._timeline.asReadonly();
  readonly candidateId = this._candidateId.asReadonly();

  readonly output = computed(() => this._response()?.output ?? null);
  readonly evidence = computed((): EvidenceRef[] => []);
  readonly isRunning = computed(() => this._phase() === 'running');

  setContext(workflowId: string, candidateId: string): void {
    this._workflowId.set(workflowId);
    this._candidateId.set(candidateId);
    const twoWeeks = new Date();
    twoWeeks.setDate(twoWeeks.getDate() + 14);
    this._startDate.set(twoWeeks.toISOString().slice(0, 10));
    this.loadTimeline(workflowId);
  }

  setStartDate(date: string): void { this._startDate.set(date); }

  generate(): void {
    const wfId = this._workflowId();
    const candidateId = this._candidateId();
    const startDate = this._startDate();
    if (!wfId || !candidateId || !startDate) return;
    this._phase.set('running');
    this._errorMessage.set('');
    this.onboardingApi.generate({
      workflow_id: wfId, candidate_id: candidateId, start_date: startDate,
    }).subscribe({
      next: resp => {
        this._response.set(resp);
        this._phase.set('awaiting_decision');
      },
      error: err => {
        this._errorMessage.set(err?.error?.message ?? 'Failed to generate onboarding plan.');
        this._phase.set('error');
      },
    });
  }

  postAction(action: ActionType, reason?: string): void {
    const wfId = this._workflowId();
    if (!wfId) return;
    const stage: Stage = 'onboarding';
    this.workflowApi.postAction(wfId, {
      stage, action, reason, target_output_id: this._response()?.output_id,
    }).subscribe({
      next: resp => {
        this._timeline.update(t => [resp.event, ...t]);
        if (action === 'approve') this._phase.set('approved');
        else if (action === 'reject') this._phase.set('idle');
        else if (action === 'regenerate') this.generate();
      },
      error: () => { if (action === 'approve') this._phase.set('approved'); },
    });
  }

  private loadTimeline(workflowId: string): void {
    this.workflowApi.getTimeline(workflowId).subscribe({
      next: events => this._timeline.set(events),
      error: () => {},
    });
  }
}
