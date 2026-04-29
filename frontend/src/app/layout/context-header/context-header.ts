import { Component, input } from '@angular/core';
import { RouterLink } from '@angular/router';
import { StageStatus } from '../../core/models/common.models';

@Component({
  selector: 'app-context-header',
  imports: [RouterLink],
  template: `
    <header class="header" role="banner">
      <a class="header__brand" routerLink="/workflows" aria-label="EatClub Talent Studio home">
        <span class="header__logo">🍴</span>
        <span class="header__name">Talent Studio</span>
      </a>

      <div class="header__context">
        @if (roleTitle()) {
          <div class="header__pill header__pill--role">
            <span class="header__pill-label">Role</span>
            <span class="header__pill-value">{{ roleTitle() }}</span>
          </div>
        }
        @if (requisitionId()) {
          <div class="header__pill">
            <span class="header__pill-label">Req</span>
            <span class="header__pill-value">{{ requisitionId() }}</span>
          </div>
        }
        @if (currentStage()) {
          <div class="header__pill">
            <span class="header__pill-label">Stage</span>
            <span class="header__pill-value">{{ currentStage() }}</span>
          </div>
        }
        @if (stageStatus()) {
          <span class="header__status status--{{ stageStatus() }}">{{ stageStatus() }}</span>
        }
      </div>

      <div class="header__actions">
        @if (lastUpdated()) {
          <span class="header__updated">Saved {{ lastUpdated() }}</span>
        }
      </div>
    </header>
  `,
  styles: [`
    .header {
      display: flex; align-items: center; gap: 16px;
      padding: 0 24px; height: 56px;
      background: linear-gradient(135deg, #EBC832 0%, #e8e099 100%);
      border-bottom: 1px solid rgba(0,0,0,0.08); position: sticky; top: 0; z-index: 100;
    }
    .header__brand {
      display: flex; align-items: center; gap: 8px;
      text-decoration: none; color: #1A1A1A; flex-shrink: 0;
    }
    .header__logo { font-size: 22px; line-height: 1; }
    .header__name { font-weight: 700; font-size: 15px; letter-spacing: -0.02em; }
    .header__context { display: flex; align-items: center; gap: 8px; flex: 1; overflow: hidden; }
    .header__pill {
      display: flex; align-items: center; gap: 4px;
      background: rgba(255,255,255,0.55); border-radius: 6px;
      padding: 3px 10px; font-size: 13px;
    }
    .header__pill--role { background: rgba(26,26,26,0.1); }
    .header__pill-label { font-weight: 500; color: rgba(26,26,26,0.6); font-size: 11px; text-transform: uppercase; letter-spacing: 0.05em; }
    .header__pill-value { font-weight: 700; color: #1A1A1A; }
    .header__status {
      padding: 3px 10px; border-radius: 20px; font-size: 11px; font-weight: 700;
      text-transform: uppercase; letter-spacing: 0.06em;
    }
    .status--pending        { background: #f3f4f6; color: #6b7280; }
    .status--running        { background: #dbeafe; color: #1e40af; }
    .status--awaiting_decision { background: #fef9c3; color: #854d0e; }
    .status--approved       { background: #dcfce7; color: #166534; }
    .status--rejected       { background: #fee2e2; color: #991b1b; }
    .status--regenerating   { background: #f3e8ff; color: #6b21a8; }
    .status--done           { background: #dcfce7; color: #166534; }
    .header__actions { display: flex; align-items: center; gap: 12px; flex-shrink: 0; }
    .header__updated { font-size: 12px; color: rgba(26,26,26,0.5); }
  `],
})
export class ContextHeader {
  readonly roleTitle = input('');
  readonly requisitionId = input('');
  readonly currentStage = input('');
  readonly stageStatus = input<StageStatus | ''>('');
  readonly lastUpdated = input('');
}
