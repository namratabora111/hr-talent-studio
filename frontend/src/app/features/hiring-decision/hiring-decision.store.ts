import { computed, inject, Injectable, signal } from '@angular/core';
import { HiringDecisionApiService } from '../../core/services/hiring-decision-api.service';
import { WorkflowApiService } from '../../core/services/workflow-api.service';
import { HiringDecisionSynthesizeResponse } from '../../core/models/hiring-decision.models';
import { ActionType, EvidenceRef, Stage } from '../../core/models/common.models';
import { TimelineEntry } from '../../core/models/workflow.models';

export type HiringDecisionPhase = 'idle' | 'running' | 'awaiting_decision' | 'approved' | 'error';

@Injectable()
export class HiringDecisionStore {
  private readonly decisionApi = inject(HiringDecisionApiService);
  private readonly workflowApi = inject(WorkflowApiService);

  private readonly _phase = signal<HiringDecisionPhase>('idle');
  private readonly _workflowId = signal('');
  private readonly _candidateId = signal('');
  private readonly _panelNotes = signal('');
  private readonly _response = signal<HiringDecisionSynthesizeResponse | null>(null);
  private readonly _errorMessage = signal('');
  private readonly _timeline = signal<TimelineEntry[]>([]);

  readonly phase = this._phase.asReadonly();
  readonly panelNotes = this._panelNotes.asReadonly();
  readonly response = this._response.asReadonly();
  readonly errorMessage = this._errorMessage.asReadonly();
  readonly timeline = this._timeline.asReadonly();
  readonly candidateId = this._candidateId.asReadonly();

  readonly output = computed(() => this._response()?.output ?? null);
  readonly evidence = computed((): EvidenceRef[] =>
    this._response()?.output.criterion_assessments.flatMap(c => c.evidence) ?? [],
  );
  readonly isRunning = computed(() => this._phase() === 'running');

  setContext(workflowId: string, candidateId: string): void {
    this._workflowId.set(workflowId);
    this._candidateId.set(candidateId);
    this.loadTimeline(workflowId);
  }

  setPanelNotes(notes: string): void { this._panelNotes.set(notes); }

  synthesize(): void {
    const wfId = this._workflowId();
    const candidateId = this._candidateId();
    const notes = this._panelNotes();
    if (!wfId || !candidateId || notes.trim().length < 10) return;
    this._phase.set('running');
    this._errorMessage.set('');
    this.decisionApi.synthesize({
      workflow_id: wfId, candidate_id: candidateId, panel_notes: notes,
    }).subscribe({
      next: resp => {
        this._response.set(resp);
        this._phase.set('awaiting_decision');
      },
      error: err => {
        this._errorMessage.set(err?.error?.message ?? 'Failed to synthesize decision.');
        this._phase.set('error');
      },
    });
  }

  postAction(action: ActionType, reason?: string): void {
    const wfId = this._workflowId();
    if (!wfId) return;
    const stage: Stage = 'hiring_decision';
    this.workflowApi.postAction(wfId, {
      stage, action, reason, target_output_id: this._response()?.output_id,
    }).subscribe({
      next: resp => {
        this._timeline.update(t => [resp.event, ...t]);
        if (action === 'approve') this._phase.set('approved');
        else if (action === 'reject') this._phase.set('idle');
        else if (action === 'regenerate') this.synthesize();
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
