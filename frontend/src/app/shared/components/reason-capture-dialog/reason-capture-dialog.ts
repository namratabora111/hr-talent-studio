import { Component, input, output, signal } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { ActionType } from '../../../core/models/common.models';

export interface ReasonCaptureResult {
  action: ActionType;
  reason: string;
}

@Component({
  selector: 'app-reason-capture-dialog',
  imports: [FormsModule],
  template: `
    @if (open()) {
      <div class="overlay" (click)="onOverlayClick($event)" role="dialog" aria-modal="true"
           [attr.aria-label]="'Reason required for ' + action()">
        <div class="dialog">
          <h3 class="dialog__title">Reason required</h3>
          <p class="dialog__desc">
            You are about to <strong>{{ actionLabel() }}</strong> this AI output.
            Please provide a brief reason for the audit record.
          </p>
          <textarea
            class="dialog__textarea"
            rows="4"
            placeholder="e.g. Scorecard criterion does not reflect current role requirements"
            [(ngModel)]="reason"
            aria-label="Reason for action"
            autofocus
          ></textarea>
          @if (showValidation() && !reason.trim()) {
            <p class="dialog__error" role="alert">A reason is required before proceeding.</p>
          }
          <div class="dialog__actions">
            <button class="btn btn--ghost" type="button" (click)="cancel()">Cancel</button>
            <button
              class="btn btn--primary"
              type="button"
              [disabled]="!reason.trim()"
              (click)="submit()"
            >
              Confirm {{ actionLabel() }}
            </button>
          </div>
        </div>
      </div>
    }
  `,
  styles: [`
    .overlay {
      position: fixed; inset: 0;
      background: rgba(0,0,0,0.5);
      display: flex; align-items: center; justify-content: center;
      z-index: 1000;
      animation: fadeIn 0.15s ease;
    }
    @keyframes fadeIn { from { opacity: 0 } to { opacity: 1 } }
    .dialog {
      background: #fff;
      border-radius: 16px;
      padding: 28px 32px;
      width: min(480px, calc(100vw - 32px));
      box-shadow: 0 20px 60px rgba(0,0,0,0.2);
    }
    .dialog__title { font-size: 18px; font-weight: 700; margin: 0 0 8px; }
    .dialog__desc { color: #555; font-size: 14px; margin: 0 0 16px; line-height: 1.5; }
    .dialog__textarea {
      width: 100%; box-sizing: border-box;
      border: 1.5px solid #d1d5db; border-radius: 10px;
      padding: 10px 14px; font-size: 14px; resize: vertical; outline: none;
      font-family: inherit;
    }
    .dialog__textarea:focus { border-color: #EBC832; box-shadow: 0 0 0 3px rgba(235,200,50,0.15); }
    .dialog__error { color: #dc2626; font-size: 13px; margin: 6px 0 0; }
    .dialog__actions {
      display: flex; justify-content: flex-end; gap: 10px; margin-top: 20px;
    }
    .btn {
      padding: 9px 20px; border-radius: 10px; font-weight: 600;
      font-size: 14px; cursor: pointer; border: none; transition: all 0.15s;
    }
    .btn--ghost { background: #f3f4f6; color: #374151; }
    .btn--ghost:hover { background: #e5e7eb; }
    .btn--primary { background: #1A1A1A; color: #EBC832; }
    .btn--primary:hover:not(:disabled) { background: #333; }
    .btn--primary:disabled { opacity: 0.4; cursor: not-allowed; }
  `],
})
export class ReasonCaptureDialog {
  readonly open = input.required<boolean>();
  readonly action = input.required<ActionType>();
  readonly confirmed = output<ReasonCaptureResult>();
  readonly cancelled = output<void>();

  protected reason = '';
  protected showValidation = signal(false);

  protected get actionLabel(): () => string {
    return () => {
      const map: Record<ActionType, string> = {
        approve: 'approve', edit: 'edit', reject: 'reject',
        regenerate: 'regenerate', override: 'override',
      };
      return map[this.action()];
    };
  }

  protected submit(): void {
    if (!this.reason.trim()) {
      this.showValidation.set(true);
      return;
    }
    this.confirmed.emit({ action: this.action(), reason: this.reason.trim() });
    this.reason = '';
    this.showValidation.set(false);
  }

  protected cancel(): void {
    this.reason = '';
    this.showValidation.set(false);
    this.cancelled.emit();
  }

  protected onOverlayClick(event: MouseEvent): void {
    if ((event.target as HTMLElement).classList.contains('overlay')) {
      this.cancel();
    }
  }
}
