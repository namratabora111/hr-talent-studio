import { Component, input, output, signal } from '@angular/core';
import { FormsModule } from '@angular/forms';

export interface ComposerInstruction {
  text: string;
}

@Component({
  selector: 'app-copilot-composer',
  imports: [FormsModule],
  template: `
    <div class="composer" role="region" aria-label="Copilot instruction composer">
      <div class="composer__inner">
        <textarea
          class="composer__input"
          rows="2"
          [placeholder]="placeholder()"
          [(ngModel)]="instruction"
          (keydown.enter)="onEnter($event)"
          aria-label="Natural language instruction for AI"
        ></textarea>
        <button
          class="composer__btn"
          type="button"
          [disabled]="!instruction.trim() || busy()"
          (click)="submit()"
          aria-label="Send instruction"
        >
          @if (busy()) {
            <span class="spinner"></span>
          } @else {
            ↑
          }
        </button>
      </div>
      <p class="composer__hint">
        Press <kbd>⌘ Enter</kbd> to send · e.g. "rewrite requirement 3 to be less vague"
      </p>
    </div>
  `,
  styles: [`
    .composer {
      background: #fff; border-top: 1px solid #e5e7eb; padding: 12px 20px 10px;
    }
    .composer__inner { display: flex; gap: 8px; align-items: flex-end; }
    .composer__input {
      flex: 1; border: 1.5px solid #d1d5db; border-radius: 10px;
      padding: 10px 14px; font-size: 14px; resize: none; outline: none;
      font-family: inherit; line-height: 1.5;
    }
    .composer__input:focus { border-color: #EBC832; box-shadow: 0 0 0 3px rgba(235,200,50,0.12); }
    .composer__btn {
      width: 40px; height: 40px; border-radius: 10px;
      background: #1A1A1A; color: #EBC832;
      border: none; font-size: 18px; cursor: pointer;
      display: flex; align-items: center; justify-content: center;
      transition: background 0.15s; flex-shrink: 0;
    }
    .composer__btn:hover:not(:disabled) { background: #333; }
    .composer__btn:disabled { opacity: 0.35; cursor: not-allowed; }
    .composer__hint { font-size: 11px; color: #9ca3af; margin: 6px 0 0; }
    kbd {
      background: #f3f4f6; border: 1px solid #d1d5db; border-radius: 4px;
      padding: 1px 4px; font-size: 11px;
    }
    .spinner {
      width: 14px; height: 14px; border: 2px solid rgba(235,200,50,0.3);
      border-top-color: #EBC832; border-radius: 50%;
      animation: spin 0.7s linear infinite;
    }
    @keyframes spin { to { transform: rotate(360deg); } }
  `],
})
export class CopilotComposer {
  readonly placeholder = input('Ask the AI or give a regeneration instruction…');
  readonly busy = input(false);
  readonly instructed = output<ComposerInstruction>();

  protected instruction = '';

  protected submit(): void {
    if (!this.instruction.trim()) return;
    this.instructed.emit({ text: this.instruction.trim() });
    this.instruction = '';
  }

  protected onEnter(event: Event): void {
    const ke = event as KeyboardEvent;
    if (ke.metaKey || ke.ctrlKey) {
      event.preventDefault();
      this.submit();
    }
  }
}
