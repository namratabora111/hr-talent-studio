import { Component, inject, OnInit, signal } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { ActivatedRoute } from '@angular/router';
import { JdOptimizerStore } from './jd-optimizer.store';
import { DecisionPanel, DecisionEvent } from '../../shared/components/decision-panel/decision-panel';
import { EvidenceDrawer } from '../../shared/components/evidence-drawer/evidence-drawer';
import { ConfidenceBadge } from '../../shared/components/confidence-badge/confidence-badge';
import { CopilotComposer, ComposerInstruction } from '../../shared/components/copilot-composer/copilot-composer';

@Component({
  selector: 'app-jd-optimizer',
  imports: [FormsModule, DecisionPanel, EvidenceDrawer, ConfidenceBadge, CopilotComposer],
  providers: [JdOptimizerStore],
  template: `
    <div class="stage">
      <!-- Center workspace -->
      <div class="stage__center">
        <!-- Input area (shown when idle/error) -->
        @if (store.phase() === 'idle' || store.phase() === 'error') {
          <section class="workspace-card">
            <h2 class="workspace-card__title">JD Optimizer</h2>
            <p class="workspace-card__desc">
              Paste a rough job description draft. The AI will polish the language, flag bias,
              and generate a structured must-have / nice-to-have scorecard.
            </p>

            <label class="field-label" for="roughJd">Rough JD draft</label>
            <textarea
              id="roughJd"
              class="textarea"
              rows="14"
              placeholder="Paste the hiring manager's rough draft here…"
              [value]="store.roughJd()"
              (input)="store.setRoughJd($any($event.target).value)"
            ></textarea>

            @if (store.phase() === 'error') {
              <div class="alert alert--error" role="alert">{{ store.errorMessage() }}</div>
            }

            <button
              class="btn btn--primary"
              type="button"
              [disabled]="!store.roughJd().trim()"
              (click)="store.optimize()"
            >
              ✨ Optimise JD
            </button>
          </section>
        }

        <!-- Loading state -->
        @if (store.phase() === 'running') {
          <section class="workspace-card workspace-card--loading">
            <div class="loading-spinner"></div>
            <p class="loading-text">Analysing draft, checking for bias, building scorecard…</p>
          </section>
        }

        <!-- AI output — awaiting decision or approved -->
        @if (store.phase() === 'awaiting_decision' || store.phase() === 'approved') {
          @let output = store.output();
          @if (output) {
            <section class="workspace-card">
              <div class="output-header">
                <h2 class="workspace-card__title">Polished JD</h2>
                <app-confidence-badge [confidence]="output.confidence" />
                @if (store.phase() === 'approved') {
                  <span class="approved-badge">Approved ✓</span>
                }
              </div>

              <!-- Decision controls (locked when approved) -->
              @if (store.phase() === 'awaiting_decision') {
                <app-decision-panel
                  stageLabel="JD Optimizer"
                  (decision)="onDecision($event)"
                />
              }

              <!-- Summary of changes -->
              @if (output.summary_of_changes.length) {
                <details class="changes-list" open>
                  <summary class="changes-list__heading">Changes made ({{ output.summary_of_changes.length }})</summary>
                  <ul class="changes-list__items">
                    @for (change of output.summary_of_changes; track change) {
                      <li>{{ change }}</li>
                    }
                  </ul>
                </details>
              }

              <!-- Polished JD markdown (rendered as pre for now) -->
              <div class="jd-preview" tabindex="0" aria-label="Polished job description">
                <pre class="jd-preview__content">{{ output.polished_jd_markdown }}</pre>
              </div>

              <!-- Bias flags -->
              @if (output.bias_flags.length) {
                <section class="bias-section">
                  <h3 class="bias-section__title">
                    Bias &amp; clarity flags ({{ output.bias_flags.length }})
                  </h3>
                  @for (flag of output.bias_flags; track flag.message) {
                    <div class="bias-flag bias-flag--{{ flag.severity }}">
                      <span class="bias-flag__badge">{{ flag.severity }}</span>
                      <div class="bias-flag__body">
                        <p class="bias-flag__message">{{ flag.message }}</p>
                        @if (flag.excerpt) {
                          <blockquote class="bias-flag__excerpt">"{{ flag.excerpt }}"</blockquote>
                        }
                      </div>
                    </div>
                  }
                </section>
              }

              <!-- Scorecard -->
              <section class="scorecard">
                <h3 class="scorecard__title">Recruiter Scorecard</h3>
                <div class="scorecard__grid">
                  <div class="scorecard__col">
                    <h4 class="scorecard__col-title">Must-haves</h4>
                    @for (item of output.scorecard.must_have; track item.label) {
                      <div class="scorecard-item">
                        <span class="scorecard-item__label">{{ item.label }}</span>
                        <span class="scorecard-item__weight">{{ (item.weight * 100).toFixed(0) }}%</span>
                        @if (item.rationale) {
                          <p class="scorecard-item__rationale">{{ item.rationale }}</p>
                        }
                      </div>
                    }
                  </div>
                  <div class="scorecard__col">
                    <h4 class="scorecard__col-title">Nice-to-haves</h4>
                    @for (item of output.scorecard.nice_to_have; track item.label) {
                      <div class="scorecard-item scorecard-item--nice">
                        <span class="scorecard-item__label">{{ item.label }}</span>
                        <span class="scorecard-item__weight">{{ (item.weight * 100).toFixed(0) }}%</span>
                      </div>
                    }
                  </div>
                </div>
              </section>
            </section>
          }
        }

        <!-- Composer -->
        <app-copilot-composer
          placeholder="Give a regeneration instruction, e.g. 'make the requirements less vague'"
          [busy]="store.isRunning()"
          (instructed)="onInstruction($event)"
        />
      </div>

      <!-- Right drawer -->
      <app-evidence-drawer
        [open]="drawerOpen()"
        [evidence]="store.evidence()"
        [timeline]="store.timeline()"
        (closed)="drawerOpen.set(false)"
      />
    </div>
  `,
  styles: [`
    .stage {
      display: flex; flex: 1; overflow: hidden;
    }
    .stage__center {
      flex: 1; overflow-y: auto; padding: 24px;
      display: flex; flex-direction: column; gap: 0;
    }
    .workspace-card {
      background: #fff; border-radius: 16px; border: 1px solid #e5e7eb;
      padding: 28px; margin-bottom: 16px;
    }
    .workspace-card--loading {
      display: flex; flex-direction: column; align-items: center;
      justify-content: center; min-height: 200px; gap: 16px;
    }
    .workspace-card__title { font-size: 20px; font-weight: 700; margin: 0 0 6px; }
    .workspace-card__desc { color: #6b7280; font-size: 14px; margin: 0 0 20px; line-height: 1.6; }
    .field-label { display: block; font-size: 13px; font-weight: 600; margin-bottom: 6px; color: #374151; }
    .textarea {
      width: 100%; box-sizing: border-box;
      border: 1.5px solid #d1d5db; border-radius: 10px;
      padding: 12px 14px; font-size: 14px; resize: vertical; outline: none;
      font-family: inherit; line-height: 1.6;
    }
    .textarea:focus { border-color: #EBC832; box-shadow: 0 0 0 3px rgba(235,200,50,0.12); }
    .alert { padding: 12px 16px; border-radius: 10px; font-size: 14px; margin: 12px 0; }
    .alert--error { background: #fee2e2; color: #991b1b; border: 1px solid #fca5a5; }
    .btn { padding: 10px 22px; border-radius: 10px; font-size: 14px; font-weight: 700; cursor: pointer; border: none; font-family: inherit; }
    .btn--primary { background: #1A1A1A; color: #EBC832; margin-top: 16px; }
    .btn--primary:hover:not(:disabled) { background: #333; }
    .btn--primary:disabled { opacity: 0.4; cursor: not-allowed; }
    .loading-spinner {
      width: 40px; height: 40px; border: 3px solid #e5e7eb;
      border-top-color: #EBC832; border-radius: 50%;
      animation: spin 0.8s linear infinite;
    }
    @keyframes spin { to { transform: rotate(360deg); } }
    .loading-text { color: #6b7280; font-size: 14px; }
    .output-header { display: flex; align-items: center; gap: 12px; flex-wrap: wrap; margin-bottom: 16px; }
    .output-header .workspace-card__title { margin: 0; }
    .approved-badge { background: #dcfce7; color: #166534; padding: 4px 12px; border-radius: 20px; font-size: 12px; font-weight: 700; }
    .changes-list { border: 1px solid #e5e7eb; border-radius: 10px; padding: 12px 16px; margin: 16px 0; }
    .changes-list__heading { font-weight: 600; font-size: 14px; cursor: pointer; }
    .changes-list__items { margin: 10px 0 0; padding-left: 20px; font-size: 13px; color: #374151; line-height: 1.8; }
    .jd-preview { background: #f9fafb; border-radius: 10px; border: 1px solid #e5e7eb; margin: 16px 0; max-height: 400px; overflow-y: auto; }
    .jd-preview__content { margin: 0; padding: 16px 20px; font-size: 13px; line-height: 1.8; white-space: pre-wrap; color: #1f2937; }
    .bias-section { margin: 20px 0; }
    .bias-section__title { font-size: 15px; font-weight: 700; margin: 0 0 12px; }
    .bias-flag { display: flex; gap: 10px; padding: 12px; border-radius: 10px; margin-bottom: 8px; }
    .bias-flag--info   { background: #eff6ff; }
    .bias-flag--warn   { background: #fffbeb; }
    .bias-flag--block  { background: #fef2f2; }
    .bias-flag__badge {
      flex-shrink: 0; padding: 2px 8px; border-radius: 6px;
      font-size: 11px; font-weight: 700; text-transform: uppercase; align-self: flex-start;
    }
    .bias-flag--info  .bias-flag__badge  { background: #bfdbfe; color: #1e40af; }
    .bias-flag--warn  .bias-flag__badge  { background: #fde68a; color: #92400e; }
    .bias-flag--block .bias-flag__badge  { background: #fca5a5; color: #7f1d1d; }
    .bias-flag__message { font-size: 13px; font-weight: 600; margin: 0 0 4px; }
    .bias-flag__excerpt { font-size: 12px; color: #6b7280; margin: 4px 0 0; font-style: italic; }
    .scorecard { margin-top: 24px; }
    .scorecard__title { font-size: 15px; font-weight: 700; margin: 0 0 16px; }
    .scorecard__grid { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }
    .scorecard__col-title { font-size: 13px; font-weight: 700; color: #6b7280; text-transform: uppercase; letter-spacing: 0.05em; margin: 0 0 10px; }
    .scorecard-item { background: #f9fafb; border-radius: 8px; padding: 10px 12px; margin-bottom: 8px; }
    .scorecard-item--nice { background: #f3f4f6; }
    .scorecard-item__label { font-size: 14px; font-weight: 600; display: block; }
    .scorecard-item__weight { font-size: 12px; color: #6b7280; }
    .scorecard-item__rationale { font-size: 12px; color: #6b7280; margin: 4px 0 0; }
  `],
})
export class JdOptimizer implements OnInit {
  protected readonly store = inject(JdOptimizerStore);
  protected readonly route = inject(ActivatedRoute);
  protected drawerOpen = signal(true);

  ngOnInit(): void {
    const id = this.route.snapshot.paramMap.get('id') ?? 'demo';
    this.store.setWorkflowId(id);
  }

  protected onDecision(event: DecisionEvent): void {
    this.store.postAction(event.action, event.reason);
  }

  protected onInstruction(inst: ComposerInstruction): void {
    this.store.optimize(inst.text);
  }
}
