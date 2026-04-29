import { Component, inject, OnInit, signal } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { ActivatedRoute } from '@angular/router';
import { ScreeningStore } from './screening.store';
import { DecisionPanel, DecisionEvent } from '../../shared/components/decision-panel/decision-panel';
import { EvidenceDrawer } from '../../shared/components/evidence-drawer/evidence-drawer';
import { ConfidenceBadge } from '../../shared/components/confidence-badge/confidence-badge';
import { CopilotComposer, ComposerInstruction } from '../../shared/components/copilot-composer/copilot-composer';
import { CandidateAssessment } from '../../core/models/screening.models';

@Component({
  selector: 'app-screening',
  imports: [FormsModule, DecisionPanel, EvidenceDrawer, ConfidenceBadge, CopilotComposer],
  providers: [ScreeningStore],
  template: `
    <div class="stage">
      <div class="stage__center">

        <!-- Setup: idle state -->
        @if (store.phase() === 'idle' || store.phase() === 'failed') {
          <section class="workspace-card">
            <h2 class="workspace-card__title">CV Screening</h2>
            <p class="workspace-card__desc">
              Paste a job description and provide candidate data to run AI-assisted screening
              against the scorecard. Results are ranked and subject to bias review.
            </p>

            <label class="field-label" for="jdText">Job description (markdown)</label>
            <textarea
              id="jdText"
              class="textarea"
              rows="8"
              placeholder="Paste the approved JD from Stage 1, or enter a JD directly…"
              [value]="store.jdMarkdown()"
              (input)="store.setJdMarkdown($any($event.target).value)"
            ></textarea>

            <!-- Candidate input table -->
            <div class="candidate-setup">
              <div class="candidate-setup__header">
                <h3 class="candidate-setup__title">Candidates</h3>
                <button class="btn btn--ghost btn--sm" type="button" (click)="addCandidate()">+ Add candidate</button>
              </div>
              @if (!candidateRows().length) {
                <p class="candidate-setup__empty">No candidates added yet. Click "Add candidate" to begin.</p>
              }
              @for (row of candidateRows(); track row.id; let i = $index) {
                <div class="candidate-row">
                  <input
                    class="input"
                    placeholder="Candidate name"
                    [(ngModel)]="row.name"
                    [attr.aria-label]="'Candidate ' + (i + 1) + ' name'"
                  />
                  <textarea
                    class="textarea textarea--sm"
                    rows="3"
                    placeholder="Paste CV text…"
                    [(ngModel)]="row.cv"
                    [attr.aria-label]="'Candidate ' + (i + 1) + ' CV text'"
                  ></textarea>
                  <button class="btn btn--danger btn--sm" type="button" (click)="removeCandidate(i)">Remove</button>
                </div>
              }
            </div>

            @if (store.phase() === 'failed') {
              <div class="alert alert--error" role="alert">{{ store.errorMessage() }}</div>
            }

            <button
              class="btn btn--primary"
              type="button"
              [disabled]="!canRun()"
              (click)="runScreening()"
            >
              🔍 Screen candidates
            </button>
          </section>
        }

        <!-- Running / polling -->
        @if (store.phase() === 'submitting' || store.phase() === 'polling') {
          <section class="workspace-card workspace-card--loading">
            <div class="loading-spinner"></div>
            <div class="progress-bar">
              <div class="progress-bar__fill" [style.width.%]="store.progress()"></div>
            </div>
            <p class="loading-text">
              Screening candidates… {{ store.progress() }}%
              @if (store.jobStatus()?.candidates_completed) {
                ({{ store.jobStatus()?.candidates_completed }}/{{ store.jobStatus()?.candidates_total }})
              }
            </p>
          </section>
        }

        <!-- Results -->
        @if (store.phase() === 'completed') {
          <section class="workspace-card">
            <div class="output-header">
              <h2 class="workspace-card__title">Screening Results</h2>
              <span class="result-count">{{ store.assessments().length }} candidates</span>
            </div>

            <app-decision-panel
              stageLabel="Screening"
              (decision)="onStageDecision($event)"
            />

            <!-- Bias review summary -->
            @if (store.biasReview()) {
              @let bias = store.biasReview()!;
              <div class="bias-banner">
                <span class="bias-banner__icon">🛡</span>
                <div>
                  <strong>Bias review:</strong> {{ bias.summary }}
                  @if (bias.fairness_flags.length) {
                    <ul class="bias-banner__flags">
                      @for (flag of bias.fairness_flags; track flag) {
                        <li>{{ flag }}</li>
                      }
                    </ul>
                  }
                </div>
              </div>
            }

            <!-- Ranked candidates -->
            <div class="candidate-list">
              @for (assessment of store.assessments(); track assessment.candidate_id; let rank = $index) {
                <div class="candidate-card" [class.candidate-card--advance]="assessment.recommendation === 'advance'"
                     [class.candidate-card--hold]="assessment.recommendation === 'hold'"
                     [class.candidate-card--decline]="assessment.recommendation === 'decline'">
                  <div class="candidate-card__header">
                    <span class="candidate-card__rank">#{{ rank + 1 }}</span>
                    <strong class="candidate-card__name">{{ assessment.candidate_name }}</strong>
                    <span class="rec-badge rec-badge--{{ assessment.recommendation }}">
                      {{ assessment.recommendation }}
                    </span>
                    <app-confidence-badge [confidence]="assessment.confidence" />
                    <span class="fit-score">{{ (assessment.overall_fit_score * 100).toFixed(0) }}/100</span>
                  </div>
                  <p class="candidate-card__summary">{{ assessment.one_line_summary }}</p>

                  <!-- Per-candidate HITL decision -->
                  <div class="candidate-card__decision">
                    <span class="field-label-inline">Your decision:</span>
                    <div class="decision-selector" role="radiogroup" [attr.aria-label]="'Decision for ' + assessment.candidate_name">
                      @for (opt of candidateDecisionOptions; track opt.value) {
                        <label class="decision-opt" [class.decision-opt--selected]="store.decisionMap()[assessment.candidate_id] === opt.value">
                          <input
                            type="radio"
                            [name]="'decision-' + assessment.candidate_id"
                            [value]="opt.value"
                            [checked]="store.decisionMap()[assessment.candidate_id] === opt.value"
                            (change)="store.setCandidateDecision(assessment.candidate_id, opt.value)"
                          />
                          {{ opt.label }}
                        </label>
                      }
                    </div>
                  </div>

                  <!-- Expandable detail -->
                  <details class="candidate-detail">
                    <summary>Strengths, gaps &amp; risks</summary>
                    <div class="candidate-detail__grid">
                      <div>
                        <h5>Strengths</h5>
                        <ul>@for (s of assessment.strengths; track s) { <li>{{ s }}</li> }</ul>
                      </div>
                      <div>
                        <h5>Gaps</h5>
                        <ul>@for (g of assessment.gaps; track g) { <li>{{ g }}</li> }</ul>
                      </div>
                    </div>
                  </details>
                </div>
              }
            </div>
          </section>
        }

        <app-copilot-composer
          placeholder="Ask about the shortlist, e.g. 'why is candidate A ranked above candidate B?'"
          [busy]="store.isPolling()"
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
    .field-label { display: block; font-size: 13px; font-weight: 600; margin-bottom: 6px; color: #374151; }
    .field-label-inline { font-size: 12px; font-weight: 600; color: #6b7280; margin-right: 8px; }
    .textarea { width: 100%; box-sizing: border-box; border: 1.5px solid #d1d5db; border-radius: 10px; padding: 12px 14px; font-size: 14px; resize: vertical; outline: none; font-family: inherit; line-height: 1.6; }
    .textarea--sm { min-height: 60px; }
    .textarea:focus { border-color: #EBC832; box-shadow: 0 0 0 3px rgba(235,200,50,0.12); }
    .input { width: 100%; box-sizing: border-box; border: 1.5px solid #d1d5db; border-radius: 10px; padding: 9px 14px; font-size: 14px; outline: none; font-family: inherit; }
    .input:focus { border-color: #EBC832; }
    .alert { padding: 12px 16px; border-radius: 10px; font-size: 14px; margin: 12px 0; }
    .alert--error { background: #fee2e2; color: #991b1b; }
    .btn { padding: 9px 18px; border-radius: 10px; font-size: 13px; font-weight: 700; cursor: pointer; border: 1px solid transparent; font-family: inherit; transition: all 0.15s; }
    .btn--primary { background: #1A1A1A; color: #EBC832; border-color: #1A1A1A; margin-top: 16px; }
    .btn--primary:hover:not(:disabled) { background: #333; }
    .btn--primary:disabled { opacity: 0.4; cursor: not-allowed; }
    .btn--ghost { background: #f3f4f6; color: #374151; border-color: #d1d5db; }
    .btn--ghost:hover { background: #e5e7eb; }
    .btn--danger { background: #fee2e2; color: #991b1b; border-color: #fca5a5; }
    .btn--sm { padding: 5px 12px; font-size: 12px; }
    .loading-spinner { width: 40px; height: 40px; border: 3px solid #e5e7eb; border-top-color: #EBC832; border-radius: 50%; animation: spin 0.8s linear infinite; }
    @keyframes spin { to { transform: rotate(360deg); } }
    .loading-text { color: #6b7280; font-size: 14px; }
    .progress-bar { width: 300px; height: 6px; background: #e5e7eb; border-radius: 3px; overflow: hidden; }
    .progress-bar__fill { height: 100%; background: #EBC832; transition: width 0.5s ease; border-radius: 3px; }
    .candidate-setup { margin: 20px 0; }
    .candidate-setup__header { display: flex; align-items: center; justify-content: space-between; margin-bottom: 12px; }
    .candidate-setup__title { font-size: 15px; font-weight: 700; margin: 0; }
    .candidate-setup__empty { color: #9ca3af; font-size: 14px; text-align: center; padding: 24px; border: 2px dashed #e5e7eb; border-radius: 10px; }
    .candidate-row { display: grid; grid-template-columns: 1fr 2fr auto; gap: 10px; padding: 12px; border: 1px solid #e5e7eb; border-radius: 10px; margin-bottom: 8px; align-items: start; }
    .output-header { display: flex; align-items: center; gap: 12px; flex-wrap: wrap; margin-bottom: 16px; }
    .result-count { background: #f3f4f6; color: #374151; padding: 3px 10px; border-radius: 20px; font-size: 12px; font-weight: 600; }
    .bias-banner { display: flex; gap: 12px; background: #fffbeb; border: 1px solid #fde68a; border-radius: 10px; padding: 14px; margin: 16px 0; }
    .bias-banner__icon { font-size: 20px; flex-shrink: 0; }
    .bias-banner__flags { margin: 6px 0 0; padding-left: 18px; font-size: 13px; color: #6b7280; }
    .candidate-list { display: flex; flex-direction: column; gap: 12px; margin-top: 16px; }
    .candidate-card { border-radius: 12px; border: 1.5px solid #e5e7eb; padding: 16px; }
    .candidate-card--advance { border-color: #86efac; }
    .candidate-card--hold    { border-color: #fde68a; }
    .candidate-card--decline { border-color: #fca5a5; }
    .candidate-card__header { display: flex; align-items: center; gap: 10px; flex-wrap: wrap; margin-bottom: 8px; }
    .candidate-card__rank { font-size: 13px; font-weight: 700; color: #9ca3af; }
    .candidate-card__name { font-size: 15px; font-weight: 700; }
    .candidate-card__summary { font-size: 13px; color: #6b7280; margin: 0 0 12px; line-height: 1.5; }
    .rec-badge { padding: 3px 10px; border-radius: 20px; font-size: 11px; font-weight: 700; text-transform: uppercase; }
    .rec-badge--advance { background: #dcfce7; color: #166534; }
    .rec-badge--hold    { background: #fef9c3; color: #854d0e; }
    .rec-badge--decline { background: #fee2e2; color: #991b1b; }
    .fit-score { font-size: 13px; font-weight: 700; color: #374151; margin-left: auto; }
    .candidate-card__decision { display: flex; align-items: center; flex-wrap: wrap; gap: 6px; margin-bottom: 12px; }
    .decision-selector { display: flex; gap: 6px; flex-wrap: wrap; }
    .decision-opt {
      display: flex; align-items: center; gap: 4px;
      padding: 5px 12px; border-radius: 8px; cursor: pointer;
      border: 1.5px solid #e5e7eb; font-size: 12px; font-weight: 600;
      transition: all 0.12s; user-select: none;
    }
    .decision-opt input { position: absolute; opacity: 0; width: 0; height: 0; }
    .decision-opt--selected { border-color: #1A1A1A; background: #1A1A1A; color: #EBC832; }
    .candidate-detail { margin-top: 8px; font-size: 13px; }
    .candidate-detail summary { cursor: pointer; color: #6b7280; font-size: 12px; }
    .candidate-detail__grid { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; margin-top: 10px; }
    .candidate-detail h5 { font-size: 13px; font-weight: 700; margin: 0 0 6px; }
    .candidate-detail ul { margin: 0; padding-left: 16px; }
    .candidate-detail li { margin-bottom: 4px; color: #374151; }
  `],
})
export class Screening implements OnInit {
  protected readonly store = inject(ScreeningStore);
  protected readonly route = inject(ActivatedRoute);
  protected drawerOpen = signal(true);

  protected candidateRows = signal<{ id: string; name: string; cv: string }[]>([]);
  protected readonly candidateDecisionOptions = [
    { label: 'Advance', value: 'approve' as const },
    { label: 'Hold', value: 'edit' as const },
    { label: 'Decline', value: 'reject' as const },
  ];

  ngOnInit(): void {
    const id = this.route.snapshot.paramMap.get('id') ?? 'demo';
    this.store.setWorkflowId(id);
  }

  protected canRun(): boolean {
    return !!(
      this.store.jdMarkdown().trim() &&
      this.candidateRows().length > 0 &&
      this.candidateRows().every(r => r.name.trim() && r.cv.trim())
    );
  }

  protected addCandidate(): void {
    this.candidateRows.update(rows => [
      ...rows,
      { id: crypto.randomUUID(), name: '', cv: '' },
    ]);
  }

  protected removeCandidate(index: number): void {
    this.candidateRows.update(rows => rows.filter((_, i) => i !== index));
  }

  protected runScreening(): void {
    const candidates = this.candidateRows().map(r => ({
      candidate_id: r.id,
      display_name: r.name,
      cv_text: r.cv,
    }));
    this.store.setCandidates(candidates);
    this.store.runScreening();
  }

  protected onStageDecision(event: DecisionEvent): void {
    this.store.postStageAction(event.action, event.reason);
  }

  protected onInstruction(inst: ComposerInstruction): void {
    console.info('Screening instruction:', inst.text);
  }
}
