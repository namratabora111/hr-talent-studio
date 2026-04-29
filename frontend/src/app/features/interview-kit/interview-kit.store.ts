import { computed, inject, Injectable, signal } from '@angular/core';
import { InterviewKitApiService } from '../../core/services/interview-kit-api.service';
import { WorkflowApiService } from '../../core/services/workflow-api.service';
import { InterviewKit, InterviewKitGenerateResponse } from '../../core/models/interview-kit.models';
import { ActionType, EvidenceRef, Stage } from '../../core/models/common.models';
import { TimelineEntry } from '../../core/models/workflow.models';

export type KitPhase = 'idle' | 'running' | 'awaiting_decision' | 'approved' | 'error';

@Injectable()
export class InterviewKitStore {
  private readonly kitApi = inject(InterviewKitApiService);
  private readonly workflowApi = inject(WorkflowApiService);

  private readonly _phase = signal<KitPhase>('idle');
  private readonly _workflowId = signal('');
  private readonly _candidateId = signal('');
  private readonly _response = signal<InterviewKitGenerateResponse | null>(null);
  private readonly _errorMessage = signal('');
  private readonly _timeline = signal<TimelineEntry[]>([]);
  private readonly _regeneratingIndex = signal<number | null>(null);

  readonly phase = this._phase.asReadonly();
  readonly errorMessage = this._errorMessage.asReadonly();
  readonly timeline = this._timeline.asReadonly();
  readonly regeneratingIndex = this._regeneratingIndex.asReadonly();

  readonly output = computed((): InterviewKit | null => this._response()?.output ?? null);
  readonly evidence = computed((): EvidenceRef[] => []);
  readonly isRunning = computed(() => this._phase() === 'running');

  setContext(workflowId: string, candidateId: string): void {
    this._workflowId.set(workflowId);
    this._candidateId.set(candidateId);
    this.loadTimeline(workflowId);
  }

  generate(): void {
    const wfId = this._workflowId();
    if (!wfId) return;
    this._phase.set('running');
    this._errorMessage.set('');
    this.kitApi.generate({
      workflow_id: wfId,
      candidate_id: this._candidateId() || undefined,
      mode: 'full',
    }).subscribe({
      next: (resp: InterviewKitGenerateResponse) => {
        this._response.set(resp);
        this._phase.set('awaiting_decision');
      },
      error: (err: { error?: { message?: string } }) => {
        this._errorMessage.set(err?.error?.message ?? 'Failed to generate interview kit.');
        this._phase.set('error');
      },
    });
  }

  regenerateQuestion(index: number): void {
    const wfId = this._workflowId();
    if (!wfId) return;
    this._regeneratingIndex.set(index);
    this.kitApi.generate({
      workflow_id: wfId,
      candidate_id: this._candidateId() || undefined,
      mode: 'regenerate_one',
      question_index: index,
    }).subscribe({
      next: (resp: InterviewKitGenerateResponse) => {
        this._response.set(resp);
        this._regeneratingIndex.set(null);
      },
      error: () => {
        this._regeneratingIndex.set(null);
      },
    });
  }

  postAction(action: ActionType, reason?: string): void {
    const wfId = this._workflowId();
    if (!wfId) return;
    const stage: Stage = 'interview_kit';
    this.workflowApi.postAction(wfId, {
      stage, action, reason, target_output_id: this._response()?.output_id,
    }).subscribe({
      next: resp => {
        this._timeline.update(t => [resp.event, ...t]);
        if (action === 'approve') this._phase.set('approved');
        else if (action === 'reject') this._phase.set('idle');
        else if (action === 'regenerate') this.generate();
      },
      error: () => {
        if (action === 'approve') this._phase.set('approved');
      },
    });
  }

  private loadTimeline(workflowId: string): void {
    this.workflowApi.getTimeline(workflowId).subscribe({
      next: (events: TimelineEntry[]) => this._timeline.set(events),
      error: () => {},
    });
  }
}
