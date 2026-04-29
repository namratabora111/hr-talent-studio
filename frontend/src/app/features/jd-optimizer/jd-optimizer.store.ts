import { computed, inject, Injectable, signal } from '@angular/core';
import { JdApiService } from '../../core/services/jd-api.service';
import { WorkflowApiService } from '../../core/services/workflow-api.service';
import { JdOptimizeOutput, JdOptimizeResponse } from '../../core/models/jd.models';
import { ActionType, EvidenceRef, Stage } from '../../core/models/common.models';
import { WorkflowTimelineEvent } from '../../core/models/workflow.models';

export type JdStorePhase = 'idle' | 'running' | 'awaiting_decision' | 'approved' | 'error';

@Injectable()
export class JdOptimizerStore {
  private readonly jdApi = inject(JdApiService);
  private readonly workflowApi = inject(WorkflowApiService);

  private readonly _phase = signal<JdStorePhase>('idle');
  private readonly _roughJd = signal('');
  private readonly _response = signal<JdOptimizeResponse | null>(null);
  private readonly _errorMessage = signal('');
  private readonly _timeline = signal<WorkflowTimelineEvent[]>([]);
  private readonly _workflowId = signal('');

  readonly phase = this._phase.asReadonly();
  readonly roughJd = this._roughJd.asReadonly();
  readonly response = this._response.asReadonly();
  readonly errorMessage = this._errorMessage.asReadonly();
  readonly timeline = this._timeline.asReadonly();

  readonly output = computed((): JdOptimizeOutput | null => this._response()?.output ?? null);
  readonly evidence = computed((): EvidenceRef[] => this._response()?.output.evidence ?? []);
  readonly isRunning = computed(() => this._phase() === 'running');

  setWorkflowId(id: string): void {
    this._workflowId.set(id);
    this.loadTimeline(id);
  }

  setRoughJd(text: string): void {
    this._roughJd.set(text);
  }

  optimize(instruction?: string): void {
    const jd = this._roughJd();
    if (!jd.trim()) return;

    this._phase.set('running');
    this._errorMessage.set('');

    this.jdApi.optimize({
      workflow_id: this._workflowId() || undefined,
      rough_jd: instruction ? `${instruction}\n\n${jd}` : jd,
    }).subscribe({
      next: resp => {
        this._response.set(resp);
        if (!this._workflowId()) this._workflowId.set(resp.workflow_id);
        this._phase.set('awaiting_decision');
      },
      error: err => {
        this._errorMessage.set(err?.error?.message ?? 'Failed to optimize JD. Please try again.');
        this._phase.set('error');
      },
    });
  }

  postAction(action: ActionType, reason?: string): void {
    const wfId = this._workflowId();
    if (!wfId) return;

    const stage: Stage = 'jd_optimize';
    this.workflowApi.postAction(wfId, { action, stage, reason }).subscribe({
      next: event => {
        const te: WorkflowTimelineEvent = {
          event_id: event.event_id,
          stage: event.stage,
          action: event.action,
          actor: event.actor,
          reason: event.reason,
          created_at: event.created_at,
        };
        this._timeline.update(t => [te, ...t]);
        if (action === 'approve') this._phase.set('approved');
        else if (action === 'reject') this._phase.set('idle');
        else if (action === 'regenerate') this.optimize();
      },
      error: () => {
        if (action === 'approve') this._phase.set('approved');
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
