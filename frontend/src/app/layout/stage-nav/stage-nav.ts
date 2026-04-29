import { Component, input } from '@angular/core';
import { RouterLink, RouterLinkActive } from '@angular/router';
import { StageStatus } from '../../core/models/common.models';

interface StageNavItem {
  id: string;
  label: string;
  route: string;
  status: StageStatus | 'locked';
  icon: string;
}

@Component({
  selector: 'app-stage-nav',
  imports: [RouterLink, RouterLinkActive],
  template: `
    <nav class="nav" aria-label="Workflow stage navigation">
      <ol class="nav__list" role="list">
        @for (stage of stages(); track stage.id; let i = $index) {
          <li class="nav__item">
            <a
              class="nav__link"
              [class.nav__link--locked]="stage.status === 'locked'"
              [routerLink]="stage.status !== 'locked' ? stage.route : null"
              routerLinkActive="nav__link--active"
              [attr.aria-disabled]="stage.status === 'locked'"
              [attr.aria-label]="stage.label + ' — ' + stage.status"
            >
              <span class="nav__step">{{ i + 1 }}</span>
              <span class="nav__label">{{ stage.label }}</span>
              <span class="nav__dot nav__dot--{{ stage.status }}"></span>
            </a>
          </li>
        }
      </ol>
    </nav>
  `,
  styles: [`
    .nav { width: 200px; flex-shrink: 0; background: #fafafa; border-right: 1px solid #e5e7eb; padding: 20px 0; }
    .nav__list { list-style: none; margin: 0; padding: 0; }
    .nav__item { display: block; }
    .nav__link {
      display: flex; align-items: center; gap: 10px;
      padding: 11px 20px; text-decoration: none; color: #374151;
      font-size: 13px; font-weight: 500; transition: background 0.12s;
      border-left: 3px solid transparent;
    }
    .nav__link:hover:not(.nav__link--locked):not(.nav__link--active) {
      background: #f3f4f6;
    }
    .nav__link--active {
      background: #fff; border-left-color: #EBC832;
      color: #1A1A1A; font-weight: 700;
    }
    .nav__link--locked { color: #9ca3af; cursor: not-allowed; }
    .nav__step {
      width: 22px; height: 22px; border-radius: 50%;
      background: #e5e7eb; color: #6b7280;
      font-size: 11px; font-weight: 700;
      display: flex; align-items: center; justify-content: center; flex-shrink: 0;
    }
    .nav__link--active .nav__step { background: #1A1A1A; color: #EBC832; }
    .nav__label { flex: 1; }
    .nav__dot { width: 8px; height: 8px; border-radius: 50%; flex-shrink: 0; }
    .nav__dot--pending        { background: #d1d5db; }
    .nav__dot--running        { background: #60a5fa; }
    .nav__dot--awaiting_decision { background: #fbbf24; }
    .nav__dot--approved       { background: #4ade80; }
    .nav__dot--rejected       { background: #f87171; }
    .nav__dot--regenerating   { background: #c084fc; }
    .nav__dot--done           { background: #4ade80; }
    .nav__dot--locked         { background: #e5e7eb; }
  `],
})
export class StageNav {
  readonly stages = input<StageNavItem[]>([]);
}
