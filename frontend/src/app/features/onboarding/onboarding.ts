import { Component, inject, OnInit, signal } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { ActivatedRoute } from '@angular/router';
import { OnboardingStore } from './onboarding.store';
import { DecisionPanel, DecisionEvent } from '../../shared/components/decision-panel/decision-panel';
import { EvidenceDrawer } from '../../shared/components/evidence-drawer/evidence-drawer';
import { ConfidenceBadge } from '../../shared/components/confidence-badge/confidence-badge';
import { CopilotComposer, ComposerInstruction } from '../../shared/components/copilot-composer/copilot-composer';

@Component({
  selector: 'app-onboarding',
  imports: [FormsModule, DecisionPanel, EvidenceDrawer, ConfidenceBadge, CopilotComposer],
  providers: [OnboardingStore],
  template: `
    <div class="stage">
      <div class="stage__center">

        @if (store.phase() === 'idle' || store.phase() === 'error') {
          <section class="workspace-card">
            <h2 class="workspace-card__title">Onboarding Plan</h2>
            <p class="workspace-card__desc">
              Generates a personalised 30/60/90 plan with buddy match, welcome email,
              Day 1 schedule, and L&amp;D recommendations — built from the candidate's
              known gaps and the role's must-haves.
            </p>

            @if (!store.candidateId()) {
              <div class="alert alert--warn">No confirmed hire in context. Complete the Hiring Decision stage first.</div>
            } @else {
              <label class="field-label" for="startDate">Start date</label>
              <input
                id="startDate"
                type="date"
                class="input"
                [value]="store.startDate()"
                (change)="store.setStartDate($any($event.target).value)"
              />
              @if (store.phase() === 'error') {
                <div class="alert alert--error">{{ store.errorMessage() }}</div>
              }
              <button class="btn btn--primary" type="button" (click)="store.generate()">
                🌱 Generate onboarding plan
              </button>
            }
          </section>
        }

        @if (store.phase() === 'running') {
          <section class="workspace-card workspace-card--loading">
            <div class="loading-spinner"></div>
            <p class="loading-text">Designing the first 90 days, matching buddy, drafting comms…</p>
          </section>
        }

        @if (store.phase() === 'awaiting_decision' || store.phase() === 'approved') {
          @let output = store.output();
          @if (output) {
            <section class="workspace-card">
              <div class="output-header">
                <h2 class="workspace-card__title">Onboarding Plan</h2>
                <app-confidence-badge [confidence]="output.confidence" />
                @if (store.phase() === 'approved') {
                  <span class="approved-badge">Approved ✓</span>
                }
              </div>

              @if (store.phase() === 'awaiting_decision') {
                <app-decision-panel
                  stageLabel="Onboarding"
                  (decision)="onDecision($event)"
                />
              }

              <!-- Buddy match -->
              <div class="buddy-card">
                <span class="buddy-card__label">Buddy match</span>
                <strong class="buddy-card__name">{{ output.buddy_match.name }}</strong>
                <span class="buddy-card__role">{{ output.buddy_match.role }}</span>
                <p class="buddy-card__rationale">{{ output.buddy_match.rationale }}</p>
              </div>

              <!-- Welcome email -->
              <details class="section-block" open>
                <summary class="section-block__heading">Welcome email (Day 0)</summary>
                <pre class="pre-block">{{ output.welcome_email }}</pre>
              </details>

              <!-- 30/60/90 plan -->
              <h3 class="section-title">30 / 60 / 90 day plan</h3>
              <div class="phases-grid">
                @for (phase of [
                  { label: 'First 30 days', block: output.plan_30 },
                  { label: 'Days 31–60',    block: output.plan_60 },
                  { label: 'Days 61–90',    block: output.plan_90 },
                ]; track phase.label) {
                  <div class="phase-card">
                    <h4 class="phase-card__title">{{ phase.label }}</h4>
                    <p class="phase-card__subtitle">{{ phase.block.title }}</p>
                    @if (phase.block.objectives.length) {
                      <div class="phase-section">
                        <span class="phase-section__label">Objectives</span>
                        <ul>@for (o of phase.block.objectives; track o) { <li>{{ o }}</li> }</ul>
                      </div>
                    }
                    @if (phase.block.success_metrics.length) {
                      <div class="phase-section">
                        <span class="phase-section__label">Success metrics</span>
                        <ul>@for (m of phase.block.success_metrics; track m) { <li>{{ m }}</li> }</ul>
                      </div>
                    }
                  </div>
                }
              </div>

              <!-- Day 1 schedule -->
              @if (output.day_one_schedule.length) {
                <h3 class="section-title">Day 1 schedule</h3>
                <div class="schedule">
                  @for (slot of output.day_one_schedule; track slot.time_block) {
                    <div class="schedule-row">
                      <span class="schedule-time">{{ slot.time_block }}</span>
                      <span class="schedule-activity">{{ slot.activity }}</span>
                      @if (slot.owner) { <span class="schedule-owner">{{ slot.owner }}</span> }
                    </div>
                  }
                </div>
              }
            </section>
          }
        }

        <app-copilot-composer
          placeholder="Adjust the plan, e.g. 'add a focus on data tooling in the first 30 days'"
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
    .input { border: 1.5px solid #d1d5db; border-radius: 10px; padding: 9px 14px; font-size: 14px; outline: none; font-family: inherit; }
    .input:focus { border-color: #EBC832; }
    .btn { padding: 9px 18px; border-radius: 10px; font-size: 13px; font-weight: 700; cursor: pointer; border: 1px solid transparent; font-family: inherit; transition: all 0.15s; }
    .btn--primary { background: #1A1A1A; color: #EBC832; margin-top: 16px; }
    .btn--primary:hover:not(:disabled) { background: #333; }
    .btn--primary:disabled { opacity: 0.4; cursor: not-allowed; }
    .loading-spinner { width: 40px; height: 40px; border: 3px solid #e5e7eb; border-top-color: #EBC832; border-radius: 50%; animation: spin 0.8s linear infinite; }
    @keyframes spin { to { transform: rotate(360deg); } }
    .loading-text { color: #6b7280; font-size: 14px; }
    .buddy-card { display: flex; flex-direction: column; background: #f9fafb; border-radius: 12px; padding: 16px; margin: 16px 0; gap: 4px; }
    .buddy-card__label { font-size: 11px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.06em; color: #9ca3af; }
    .buddy-card__name { font-size: 16px; font-weight: 700; }
    .buddy-card__role { font-size: 13px; color: #6b7280; }
    .buddy-card__rationale { font-size: 13px; color: #374151; margin: 4px 0 0; line-height: 1.5; }
    .section-block { border: 1px solid #e5e7eb; border-radius: 10px; padding: 12px 16px; margin: 16px 0; }
    .section-block__heading { font-weight: 600; font-size: 14px; cursor: pointer; }
    .pre-block { margin: 10px 0 0; white-space: pre-wrap; font-size: 13px; line-height: 1.7; color: #374151; font-family: inherit; }
    .section-title { font-size: 15px; font-weight: 700; margin: 24px 0 12px; }
    .phases-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 12px; }
    .phase-card { background: #f9fafb; border-radius: 12px; padding: 16px; border: 1px solid #e5e7eb; }
    .phase-card__title { font-size: 13px; font-weight: 700; color: #6b7280; text-transform: uppercase; letter-spacing: 0.04em; margin: 0 0 4px; }
    .phase-card__subtitle { font-size: 14px; font-weight: 700; margin: 0 0 12px; }
    .phase-section { margin-bottom: 10px; }
    .phase-section__label { font-size: 11px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.05em; color: #9ca3af; display: block; margin-bottom: 4px; }
    .phase-section ul { margin: 0; padding-left: 16px; font-size: 13px; color: #374151; }
    .phase-section li { margin-bottom: 4px; }
    .schedule { display: flex; flex-direction: column; gap: 6px; margin-top: 8px; }
    .schedule-row { display: flex; gap: 12px; padding: 10px 14px; background: #f9fafb; border-radius: 8px; align-items: center; }
    .schedule-time { font-size: 12px; font-weight: 700; color: #6b7280; min-width: 80px; flex-shrink: 0; }
    .schedule-activity { flex: 1; font-size: 14px; font-weight: 500; }
    .schedule-owner { font-size: 12px; color: #9ca3af; }
  `],
})
export class Onboarding implements OnInit {
  protected readonly store = inject(OnboardingStore);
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
    this.store.generate();
  }
}
