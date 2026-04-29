import { Component, input } from '@angular/core';
import { DatePipe } from '@angular/common';
import { TimelineEntry } from '../../../core/models/workflow.models';
import { ActionType, Stage } from '../../../core/models/common.models';

@Component({
  selector: 'app-audit-timeline',
  imports: [DatePipe],
  template: `
    <div class="timeline">
      <h4 class="timeline__heading">Audit timeline</h4>
      @if (!events().length) {
        <p class="timeline__empty">No actions recorded yet.</p>
      }
      @for (event of events(); track event.event_id) {
        <div class="timeline__item">
          @if (event.action_type) {
            <span class="timeline__badge badge--{{ event.action_type }}">{{ actionLabel(event.action_type) }}</span>
          } @else {
            <span class="timeline__badge badge--ai">AI</span>
          }
          <div class="timeline__body">
            <span class="timeline__stage">{{ stageLabel(event.stage) }}</span>
            <span class="timeline__summary">{{ event.summary }}</span>
            @if (event.reason) {
              <span class="timeline__reason">"{{ event.reason }}"</span>
            }
            <time class="timeline__time" [dateTime]="event.created_at">
              {{ event.created_at | date:'MMM d, HH:mm' }}
            </time>
          </div>
        </div>
      }
    </div>
  `,
  styles: [`
    .timeline { padding: 0 4px; }
    .timeline__heading { font-size: 13px; font-weight: 700; color: #374151; margin: 0 0 12px; text-transform: uppercase; letter-spacing: 0.05em; }
    .timeline__empty { color: #9ca3af; font-size: 13px; text-align: center; padding: 24px 0; }
    .timeline__item {
      display: flex; align-items: flex-start; gap: 10px;
      padding: 10px 0; border-bottom: 1px solid #f3f4f6;
    }
    .timeline__item:last-child { border-bottom: none; }
    .timeline__badge {
      flex-shrink: 0; padding: 2px 8px; border-radius: 6px;
      font-size: 11px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.04em;
    }
    .badge--approve    { background: #dcfce7; color: #166534; }
    .badge--edit       { background: #dbeafe; color: #1e40af; }
    .badge--reject     { background: #fee2e2; color: #991b1b; }
    .badge--regenerate { background: #f3f4f6; color: #374151; }
    .badge--override   { background: #fff7ed; color: #9a3412; }
    .badge--ai         { background: #ede9fe; color: #4c1d95; }
    .timeline__body { display: flex; flex-direction: column; gap: 2px; min-width: 0; }
    .timeline__stage { font-size: 13px; font-weight: 600; color: #111; }
    .timeline__summary { font-size: 12px; color: #374151; }
    .timeline__reason { font-size: 12px; color: #6b7280; font-style: italic; }
    .timeline__time { font-size: 11px; color: #9ca3af; }
  `],
})
export class AuditTimeline {
  readonly events = input<TimelineEntry[]>([]);

  protected actionLabel(action: ActionType): string {
    const map: Record<ActionType, string> = {
      approve: 'Approved', edit: 'Edited', reject: 'Rejected',
      regenerate: 'Regenerated', override: 'Overridden',
    };
    return map[action] ?? action;
  }

  protected stageLabel(stage: Stage): string {
    const map: Record<Stage, string> = {
      jd_optimize: 'JD Optimizer', screening: 'Screening',
      interview_kit: 'Interview Kit', hiring_decision: 'Hiring Decision',
      onboarding: 'Onboarding',
    };
    return map[stage] ?? stage;
  }
}
