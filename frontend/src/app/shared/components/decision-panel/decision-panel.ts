import { Component, input, output, signal } from '@angular/core';
import { ActionType } from '../../../core/models/common.models';
import { ReasonCaptureDialog, ReasonCaptureResult } from '../reason-capture-dialog/reason-capture-dialog';

export interface DecisionEvent {
  action: ActionType;
  reason?: string;
}

@Component({
  selector: 'app-decision-panel',
  imports: [ReasonCaptureDialog],
  template: `
    <div class="panel" [attr.aria-label]="'Decision controls for ' + stageLabel()">
      <div class="panel__controls">
        <button
          class="ctrl ctrl--accept"
          type="button"
          [disabled]="disabled()"
          (click)="dispatch('approve')"
          aria-label="Accept AI recommendation"
        >
          <span class="ctrl__icon">✓</span> Accept
        </button>

        <button
          class="ctrl ctrl--edit"
          type="button"
          [disabled]="disabled()"
          (click)="dispatch('edit')"
          aria-label="Edit AI output"
        >
          <span class="ctrl__icon">✎</span> Edit
        </button>

        <button
          class="ctrl ctrl--reject"
          type="button"
          [disabled]="disabled()"
          (click)="openReason('reject')"
          aria-label="Reject AI output (reason required)"
        >
          <span class="ctrl__icon">✕</span> Reject
        </button>

        <button
          class="ctrl ctrl--regen"
          type="button"
          [disabled]="disabled()"
          (click)="dispatch('regenerate')"
          aria-label="Regenerate AI output"
        >
          <span class="ctrl__icon">↺</span> Regenerate
        </button>

        <button
          class="ctrl ctrl--override"
          type="button"
          [disabled]="disabled()"
          (click)="openReason('override')"
          aria-label="Override AI recommendation (reason required)"
        >
          <span class="ctrl__icon">⚠</span> Override
        </button>

        <button
          class="ctrl ctrl--why"
          type="button"
          [disabled]="disabled()"
          (click)="dispatch('approve')"
          aria-label="Ask AI to explain this recommendation"
        >
          Ask Why
        </button>
      </div>

      <app-reason-capture-dialog
        [open]="dialogOpen()"
        [action]="pendingAction()"
        (confirmed)="onReasonConfirmed($event)"
        (cancelled)="onReasonCancelled()"
      />
    </div>
  `,
  styles: [`
    .panel { padding: 12px 0; }
    .panel__controls {
      display: flex; flex-wrap: wrap; gap: 8px; align-items: center;
    }
    .ctrl {
      display: inline-flex; align-items: center; gap: 5px;
      padding: 8px 16px; border-radius: 10px; font-size: 13px;
      font-weight: 600; cursor: pointer; border: 1.5px solid transparent;
      transition: all 0.15s; font-family: inherit;
    }
    .ctrl:disabled { opacity: 0.4; cursor: not-allowed; }
    .ctrl__icon { font-size: 14px; line-height: 1; }

    .ctrl--accept  { background: #dcfce7; color: #166534; border-color: #86efac; }
    .ctrl--accept:hover:not(:disabled)  { background: #bbf7d0; }

    .ctrl--edit    { background: #dbeafe; color: #1e40af; border-color: #93c5fd; }
    .ctrl--edit:hover:not(:disabled)    { background: #bfdbfe; }

    .ctrl--reject  { background: #fee2e2; color: #991b1b; border-color: #fca5a5; }
    .ctrl--reject:hover:not(:disabled)  { background: #fecaca; }

    .ctrl--regen   { background: #f3f4f6; color: #374151; border-color: #d1d5db; }
    .ctrl--regen:hover:not(:disabled)   { background: #e5e7eb; }

    .ctrl--override { background: #fff7ed; color: #9a3412; border-color: #fdba74; }
    .ctrl--override:hover:not(:disabled) { background: #ffedd5; }

    .ctrl--why {
      background: transparent; color: #6b7280;
      border-color: #d1d5db; margin-left: auto;
    }
    .ctrl--why:hover:not(:disabled) { color: #1A1A1A; border-color: #9ca3af; }
  `],
})
export class DecisionPanel {
  readonly stageLabel = input('');
  readonly disabled = input(false);
  readonly decision = output<DecisionEvent>();

  protected dialogOpen = signal(false);
  protected pendingAction = signal<ActionType>('reject');

  protected dispatch(action: ActionType): void {
    this.decision.emit({ action });
  }

  protected openReason(action: ActionType): void {
    this.pendingAction.set(action);
    this.dialogOpen.set(true);
  }

  protected onReasonConfirmed(result: ReasonCaptureResult): void {
    this.dialogOpen.set(false);
    this.decision.emit({ action: result.action, reason: result.reason });
  }

  protected onReasonCancelled(): void {
    this.dialogOpen.set(false);
  }
}
