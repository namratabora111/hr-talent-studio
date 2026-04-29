import { Component, input } from '@angular/core';
import { Confidence } from '../../../core/models/common.models';

@Component({
  selector: 'app-confidence-badge',
  template: `
    <span class="badge badge--{{ confidence().level }}" [title]="confidence().rationale ?? ''">
      <span class="badge__dot"></span>
      {{ labelMap[confidence().level] }}
      <span class="badge__score">{{ (confidence().score * 100).toFixed(0) }}%</span>
    </span>
  `,
  styles: [`
    .badge {
      display: inline-flex;
      align-items: center;
      gap: 5px;
      padding: 3px 10px;
      border-radius: 20px;
      font-size: 12px;
      font-weight: 600;
      letter-spacing: 0.02em;
    }
    .badge--high   { background: #dcfce7; color: #166534; }
    .badge--medium { background: #fef9c3; color: #854d0e; }
    .badge--low    { background: #fee2e2; color: #991b1b; }
    .badge__dot {
      width: 6px; height: 6px; border-radius: 50%;
      background: currentColor;
    }
    .badge__score { opacity: 0.7; font-weight: 400; }
  `],
})
export class ConfidenceBadge {
  readonly confidence = input.required<Confidence>();
  readonly labelMap = { high: 'High confidence', medium: 'Medium', low: 'Low confidence' };
}
