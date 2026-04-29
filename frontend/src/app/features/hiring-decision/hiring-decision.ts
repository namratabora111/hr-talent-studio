import { Component, inject, OnInit, signal } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { ActivatedRoute } from '@angular/router';
import { HiringDecisionStore } from './hiring-decision.store';
import { DecisionPanel, DecisionEvent } from '../../shared/components/decision-panel/decision-panel';
import { EvidenceDrawer } from '../../shared/components/evidence-drawer/evidence-drawer';
import { ConfidenceBadge } from '../../shared/components/confidence-badge/confidence-badge';
import { CopilotComposer, ComposerInstruction } from '../../shared/components/copilot-composer/copilot-composer';
import { DecisionRecommendation } from '../../core/models/hiring-decision.models';

@Component({
  selector: 'app-hiring-decision',
  imports: [FormsModule, DecisionPanel, EvidenceDrawer, ConfidenceBadge, CopilotComposer],
  providers: [HiringDecisionStore],
  template: `
    <div class="stage">
      <div class="stage__center">

        @if (store.phase() === 'idle' || store.phase() === 'error') {
          <section class="workspace-card">
            <h2 class="workspace-card__title">Hiring Decision</h2>
            <p class="workspace-card__desc">
              Paste combined panel interview notes. The AI scores each criterion, flags
              potential bias in the panel's comments, and recommends hire / no-hire with
              a draft offer or decline email.
            </p>

            @if (!store.candidateId()) {
              <div class="alert alert--warn">No candidate in context. Navigate here via Screening.</div>
            } @else {
              <label class="field-label" for="panelNotes">Panel interview notes</label>
              <textarea
                id="panelNotes"
                class="textarea"
                rows="12"
                placeholder="Paste combined notes from all panelists (hiring manager, peer, people partner)…"
                [value]="store.panelNotes()"
                (input)="store.setPanelNotes($any($event.target).value)"
              ></textarea>

              @if (store.phase() === 'error') {
                <div class="alert alert--error" role="alert">{{ store.errorMessage() }}</div>
              }

              <button
                class="btn btn--primary"
                type="button"
                [disabled]="store.panelNotes().trim().length < 10"
                (click)="store.synthesize()"
              >
                ⚖️ Synthesise decision
              </button>
            }
          </section>
        }

        @if (store.phase() === 'running') {
          <section class="workspace-card workspace-card--loading">
            <div class="loading-spinner"></div>
            <p class="loading-text">Reading panel notes, scoring criteria, checking for bias…</p>
          </section>
        }

        @if (store.phase() === 'awaiting_decision' || store.phase() === 'approved') {
          @let output = store.output();
          @if (output) {
            <section class="workspace-card">
              <div class="output-header">
                <h2 class="workspace-card__title">Decision</h2>
                <span class="rec-badge rec-badge--{{ output.recommendation }}">
                  {{ recLabel(output.recommendation) }}
                </span>
                <app-confidence-badge [confidence]="output.confidence" />
                @if (store.phase() === 'approved') {
                  <span class="approved-badge">Approved ✓</span>
                }
              </div>

              @if (store.phase() === 'awaiting_decision') {
                <app-decision-panel
                  stageLabel="Hiring Decision"
                  (decision)="onDecision($event)"
                />
              }

              <p class="rationale">{{ output.rationale_summary }}</p>

              <!-- Criterion assessments -->
              <h3 class="section-title">Criterion-by-criterion assessment</h3>
              <div class="criteria-list">
                @for (c of output.criterion_assessments; track c.criterion) {
                  <div class="criterion-card criterion-card--{{ c.rating }}">
                    <span class="criterion-rating">{{ ratingLabel(c.rating) }}</span>
                    <div>
                      <strong class="criterion-name">{{ c.criterion }}</strong>
                      <p class="criterion-reasoning">{{ c.reasoning }}</p>
                    </div>
                  </div>
                }
              </div>

              <!-- Panel bias flags -->
              @if (output.panel_bias_flags.length) {
                <h3 class="section-title section-title--warn">Panel bias flags</h3>
                @for (flag of output.panel_bias_flags; track flag.message) {
                  <div class="bias-flag bias-flag--{{ flag.severity }}">
                    <span class="bias-flag__badge">{{ flag.severity }}</span>
                    <div>
                      <p class="bias-flag__message">{{ flag.message }}</p>
                      @if (flag.excerpt) {
                        <blockquote class="bias-flag__excerpt">"{{ flag.excerpt }}"</blockquote>
                      }
                    </div>
                  </div>
                }
              }

              <!-- Email draft -->
              @if (output.recommendation !== 'no_hire' && output.offer_email_draft) {
                <details class="section-block" open>
                  <summary class="section-block__heading">Offer email draft</summary>
                  <pre class="pre-block">{{ output.offer_email_draft }}</pre>
                </details>
              }
              @if (output.recommendation === 'no_hire' && output.decline_email_draft) {
                <details class="section-block" open>
                  <summary class="section-block__heading">Decline email draft</summary>
                  <pre class="pre-block">{{ output.decline_email_draft }}</pre>
                </details>
              }
            </section>
          }
        }

        <app-copilot-composer
          placeholder="Ask about the decision, e.g. 'why is criterion X rated below bar?'"
          [busy]="store.isRunning()"
          (instructed)="onInstruction($event)"
        />
      </div>

      <app-evidence-drawer
        [open]="drawerOpen()"
        [evidence]="store.evidence()"
        [timeline]="store.timeline()"
        (closed)="drawerOpen.set(false)"
      />
    </div>
  `,
  styles: [`
    .stage { display: flex; flex: 1; overflow: hidden; }
    .stage__center { flex: 1; overflow-y: auto; padding: 24px; display: flex; flex-direction: column; }
    .workspace-card { background: #fff; border-radius: 16px; border: 1px solid #e5e7eb; padding: 28px; margin-bottom: 16px; }
    .workspace-card--loading { display: flex; flex-direction: column; align-items: center; justify-content: center; min-height: 200px; gap: 16px; }
    .workspace-card__title { font-size: 20px; font-weight: 700; margin: 0 0 6px; }
    .workspace-card__desc { color: #6b7280; font-size: 14px; margin: 0 0 20px; line-height: 1.6; }
    .output-header { display: flex; align-items: center; gap: 12px; flex-wrap: wrap; margin-bottom: 16px; }
    .output-header .workspace-card__title { margin: 0; }
    .approved-badge { background: #dcfce7; color: #166534; padding: 4px 12px; border-radius: 20px; font-size: 12px; font-weight: 700; }
    .alert { padding: 12px 16px; border-radius: 10px; font-size: 14px; margin: 12px 0; }
    .alert--error { background: #fee2e2; color: #991b1b; }
    .alert--warn  { background: #fffbeb; color: #92400e; }
    .field-label { display: block; font-size: 13px; font-weight: 600; margin-bottom: 6px; color: #374151; }
    .textarea { width: 100%; box-sizing: border-box; border: 1.5px solid #d1d5db; border-radius: 10px; padding: 12px 14px; font-size: 14px; resize: vertical; outline: none; font-family: inherit; line-height: 1.6; }
    .textarea:focus { border-color: #EBC832; box-shadow: 0 0 0 3px rgba(235,200,50,0.12); }
    .btn { padding: 9px 18px; border-radius: 10px; font-size: 13px; font-weight: 700; cursor: pointer; border: 1px solid transparent; font-family: inherit; transition: all 0.15s; }
    .btn--primary { background: #1A1A1A; color: #EBC832; margin-top: 16px; }
    .btn--primary:hover:not(:disabled) { background: #333; }
    .btn--primary:disabled { opacity: 0.4; cursor: not-allowed; }
    .loading-spinner { width: 40px; height: 40px; border: 3px solid #e5e7eb; border-top-color: #EBC832; border-radius: 50%; animation: spin 0.8s linear infinite; }
    @keyframes spin { to { transform: rotate(360deg); } }
    .loading-text { color: #6b7280; font-size: 14px; }
    .rec-badge { padding: 5px 14px; border-radius: 20px; font-size: 13px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.04em; }
    .rec-badge--hire                { background: #dcfce7; color: #166534; }
    .rec-badge--hire_with_conditions { background: #fef9c3; color: #854d0e; }
    .rec-badge--no_hire             { background: #fee2e2; color: #991b1b; }
    .rationale { font-size: 15px; line-height: 1.7; color: #374151; margin: 0 0 24px; }
    .section-title { font-size: 15px; font-weight: 700; margin: 24px 0 12px; }
    .section-title--warn { color: #92400e; }
    .criteria-list { display: flex; flex-direction: column; gap: 8px; }
    .criterion-card { display: flex; gap: 12px; padding: 12px 14px; border-radius: 10px; border: 1px solid; }
    .criterion-card--below_bar { background: #fef2f2; border-color: #fca5a5; }
    .criterion-card--at_bar    { background: #fefce8; border-color: #fde047; }
    .criterion-card--above_bar { background: #f0fdf4; border-color: #86efac; }
    .criterion-rating { flex-shrink: 0; font-size: 11px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.04em; align-self: flex-start; margin-top: 2px; }
    .criterion-name { font-size: 14px; font-weight: 700; display: block; margin-bottom: 4px; }
    .criterion-reasoning { font-size: 13px; color: #4b5563; margin: 0; line-height: 1.5; }
    .bias-flag { display: flex; gap: 10px; padding: 12px; border-radius: 10px; margin-bottom: 8px; }
    .bias-flag--info  { background: #eff6ff; }
    .bias-flag--warn  { background: #fffbeb; }
    .bias-flag--block { background: #fef2f2; }
    .bias-flag__badge { flex-shrink: 0; padding: 2px 8px; border-radius: 6px; font-size: 11px; font-weight: 700; text-transform: uppercase; align-self: flex-start; }
    .bias-flag--info  .bias-flag__badge { background: #bfdbfe; color: #1e40af; }
    .bias-flag--warn  .bias-flag__badge { background: #fde68a; color: #92400e; }
    .bias-flag--block .bias-flag__badge { background: #fca5a5; color: #7f1d1d; }
    .bias-flag__message { font-size: 13px; font-weight: 600; margin: 0 0 4px; }
    .bias-flag__excerpt { font-size: 12px; color: #6b7280; margin: 4px 0 0; font-style: italic; }
    .section-block { border: 1px solid #e5e7eb; border-radius: 10px; padding: 12px 16px; margin: 16px 0; }
    .section-block__heading { font-weight: 600; font-size: 14px; cursor: pointer; }
    .pre-block { margin: 10px 0 0; white-space: pre-wrap; font-size: 13px; line-height: 1.7; color: #374151; font-family: inherit; }
  `],
})
export class HiringDecision implements OnInit {
  protected readonly store = inject(HiringDecisionStore);
  private readonly route = inject(ActivatedRoute);
  protected drawerOpen = signal(true);

  ngOnInit(): void {
    const id = this.route.snapshot.paramMap.get('id') ?? '';
    const candidateId = this.route.snapshot.queryParamMap.get('candidate') ?? '';
    this.store.setContext(id, candidateId);
  }

  protected onDecision(event: DecisionEvent): void {
    this.store.postAction(event.action, event.reason);
  }

  protected onInstruction(_inst: ComposerInstruction): void {
    this.store.synthesize();
  }

  protected recLabel(rec: DecisionRecommendation): string {
    return { hire: 'Hire', hire_with_conditions: 'Hire with conditions', no_hire: 'No hire' }[rec];
  }

  protected ratingLabel(r: 'below_bar' | 'at_bar' | 'above_bar'): string {
    return { below_bar: 'Below bar', at_bar: 'At bar', above_bar: 'Above bar' }[r];
  }
}
