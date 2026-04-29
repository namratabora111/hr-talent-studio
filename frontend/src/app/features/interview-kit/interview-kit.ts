import { Component, inject, OnInit, signal } from '@angular/core';
import { ActivatedRoute } from '@angular/router';
import { InterviewKitStore } from './interview-kit.store';
import { DecisionPanel, DecisionEvent } from '../../shared/components/decision-panel/decision-panel';
import { EvidenceDrawer } from '../../shared/components/evidence-drawer/evidence-drawer';
import { ConfidenceBadge } from '../../shared/components/confidence-badge/confidence-badge';
import { CopilotComposer, ComposerInstruction } from '../../shared/components/copilot-composer/copilot-composer';

@Component({
  selector: 'app-interview-kit',
  imports: [DecisionPanel, EvidenceDrawer, ConfidenceBadge, CopilotComposer],
  providers: [InterviewKitStore],
  template: `
    <div class="stage">
      <div class="stage__center">

        @if (store.phase() === 'idle' || store.phase() === 'error') {
          <section class="workspace-card">
            <h2 class="workspace-card__title">Interview Kit</h2>
            <p class="workspace-card__desc">
              Generates a structured interview guide with behavioural, technical, and situational
              questions tailored to the role's scorecard — with a per-question rationale and
              a scoring guide for the panel.
            </p>
            @if (store.phase() === 'error') {
              <div class="alert alert--error">{{ store.errorMessage() }}</div>
            }
            <button class="btn btn--primary" type="button" (click)="store.generate()">
              🎯 Generate interview kit
            </button>
          </section>
        }

        @if (store.phase() === 'running') {
          <section class="workspace-card workspace-card--loading">
            <div class="loading-spinner"></div>
            <p class="loading-text">Mapping competencies to questions, drafting scoring guide…</p>
          </section>
        }

        @if (store.phase() === 'awaiting_decision' || store.phase() === 'approved') {
          @let kit = store.output();
          @if (kit) {
            <section class="workspace-card">
              <div class="output-header">
                <h2 class="workspace-card__title">Interview Kit</h2>
                <app-confidence-badge [confidence]="kit.confidence" />
                <span class="meta-chip">~{{ kit.estimated_duration_mins }} min</span>
                @if (store.phase() === 'approved') {
                  <span class="approved-badge">Approved ✓</span>
                }
              </div>

              @if (store.phase() === 'awaiting_decision') {
                <app-decision-panel
                  stageLabel="Interview Kit"
                  (decision)="onDecision($event)"
                />
              }

              <!-- Scoring guide -->
              <details class="section-block" open>
                <summary class="section-block__heading">Scoring guide</summary>
                <pre class="pre-block">{{ kit.scoring_guide }}</pre>
              </details>

              <!-- Questions by type -->
              @for (type of questionTypes; track type.key) {
                @let qs = questionsOfType(kit.questions, type.key);
                @if (qs.length) {
                  <h3 class="section-title">{{ type.label }}</h3>
                  <div class="questions-list">
                    @for (q of qs; track q.id; let i = $index) {
                      <div class="question-card">
                        <div class="question-header">
                          <span class="competency-badge">{{ q.competency }}</span>
                          @if (store.phase() === 'awaiting_decision') {
                            <button
                              class="btn-regen"
                              type="button"
                              [disabled]="store.regeneratingIndex() === globalIndex(kit.questions, q.id)"
                              (click)="store.regenerateQuestion(globalIndex(kit.questions, q.id))"
                            >
                              @if (store.regeneratingIndex() === globalIndex(kit.questions, q.id)) {
                                <span class="regen-spinner"></span>
                              } @else {
                                ↻
                              }
                            </button>
                          }
                        </div>
                        <p class="question-text">{{ q.question }}</p>
                        <p class="question-rationale">{{ q.rationale }}</p>
                        @if (q.follow_ups.length) {
                          <div class="follow-ups">
                            <span class="follow-ups__label">Follow-ups</span>
                            <ul>@for (f of q.follow_ups; track f) { <li>{{ f }}</li> }</ul>
                          </div>
                        }
                      </div>
                    }
                  </div>
                }
              }
            </section>
          }
        }

        <app-copilot-composer
          placeholder="Adjust the kit, e.g. 'add a system design question for the technical section'"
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
    .meta-chip { background: #f3f4f6; color: #374151; padding: 4px 10px; border-radius: 20px; font-size: 12px; font-weight: 600; }
    .alert { padding: 12px 16px; border-radius: 10px; font-size: 14px; margin: 12px 0; }
    .alert--error { background: #fee2e2; color: #991b1b; }
    .btn { padding: 9px 18px; border-radius: 10px; font-size: 13px; font-weight: 700; cursor: pointer; border: 1px solid transparent; font-family: inherit; transition: all 0.15s; }
    .btn--primary { background: #1A1A1A; color: #EBC832; margin-top: 16px; }
    .btn--primary:hover:not(:disabled) { background: #333; }
    .loading-spinner { width: 40px; height: 40px; border: 3px solid #e5e7eb; border-top-color: #EBC832; border-radius: 50%; animation: spin 0.8s linear infinite; }
    @keyframes spin { to { transform: rotate(360deg); } }
    .loading-text { color: #6b7280; font-size: 14px; }
    .section-block { border: 1px solid #e5e7eb; border-radius: 10px; padding: 12px 16px; margin: 16px 0; }
    .section-block__heading { font-weight: 600; font-size: 14px; cursor: pointer; }
    .pre-block { margin: 10px 0 0; white-space: pre-wrap; font-size: 13px; line-height: 1.7; color: #374151; font-family: inherit; }
    .section-title { font-size: 15px; font-weight: 700; margin: 24px 0 12px; }
    .questions-list { display: flex; flex-direction: column; gap: 12px; }
    .question-card { background: #f9fafb; border-radius: 12px; padding: 16px; border: 1px solid #e5e7eb; }
    .question-header { display: flex; align-items: center; justify-content: space-between; margin-bottom: 10px; }
    .competency-badge { background: #ede9fe; color: #4c1d95; padding: 3px 10px; border-radius: 20px; font-size: 11px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.04em; }
    .question-text { font-size: 15px; font-weight: 600; color: #111827; margin: 0 0 8px; line-height: 1.5; }
    .question-rationale { font-size: 13px; color: #6b7280; margin: 0 0 10px; line-height: 1.5; font-style: italic; }
    .follow-ups { margin-top: 8px; }
    .follow-ups__label { font-size: 11px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.05em; color: #9ca3af; display: block; margin-bottom: 4px; }
    .follow-ups ul { margin: 0; padding-left: 16px; font-size: 13px; color: #374151; }
    .follow-ups li { margin-bottom: 3px; }
    .btn-regen { background: none; border: 1px solid #d1d5db; border-radius: 6px; padding: 3px 8px; font-size: 14px; cursor: pointer; color: #6b7280; transition: all 0.15s; }
    .btn-regen:hover:not(:disabled) { border-color: #EBC832; color: #1A1A1A; }
    .btn-regen:disabled { opacity: 0.4; cursor: not-allowed; }
    .regen-spinner { display: inline-block; width: 12px; height: 12px; border: 2px solid #d1d5db; border-top-color: #EBC832; border-radius: 50%; animation: spin 0.6s linear infinite; }
  `],
})
export class InterviewKit implements OnInit {
  protected readonly store = inject(InterviewKitStore);
  private readonly route = inject(ActivatedRoute);
  protected drawerOpen = signal(true);

  protected readonly questionTypes = [
    { key: 'behavioural' as const, label: 'Behavioural questions' },
    { key: 'technical' as const, label: 'Technical questions' },
    { key: 'situational' as const, label: 'Situational questions' },
  ];

  ngOnInit(): void {
    const id = this.route.snapshot.paramMap.get('id') ?? '';
    const candidateId = this.route.snapshot.queryParamMap.get('candidate') ?? '';
    this.store.setContext(id, candidateId);
  }

  protected questionsOfType(
    questions: { id: string; type: string }[],
    type: string,
  ): { id: string; type: string; question: string; rationale: string; competency: string; follow_ups: string[] }[] {
    return (questions as { id: string; type: string; question: string; rationale: string; competency: string; follow_ups: string[] }[]).filter(q => q.type === type);
  }

  protected globalIndex(
    questions: { id: string }[],
    id: string,
  ): number {
    return questions.findIndex(q => q.id === id);
  }

  protected onDecision(event: DecisionEvent): void {
    this.store.postAction(event.action, event.reason);
  }

  protected onInstruction(_inst: ComposerInstruction): void {
    this.store.generate();
  }
}
