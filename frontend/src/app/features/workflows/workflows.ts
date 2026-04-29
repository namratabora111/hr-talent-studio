import { Component } from '@angular/core';
import { RouterLink } from '@angular/router';

@Component({
  selector: 'app-workflows',
  imports: [RouterLink],
  template: `
    <div class="page">
      <div class="page__header">
        <h1 class="page__title">Workflows</h1>
        <a class="btn btn--primary" routerLink="/workflows/demo/jd">+ New workflow (demo)</a>
      </div>
      <div class="empty-state">
        <div class="empty-state__icon">📋</div>
        <h2>No active workflows</h2>
        <p>Start a new workflow to begin AI-assisted recruitment for a role.</p>
        <a class="btn btn--primary" routerLink="/workflows/demo/jd">Start demo workflow</a>
      </div>
    </div>
  `,
  styles: [`
    .page { padding: 40px; max-width: 900px; margin: 0 auto; }
    .page__header { display: flex; align-items: center; justify-content: space-between; margin-bottom: 32px; }
    .page__title { font-size: 28px; font-weight: 700; margin: 0; }
    .empty-state { text-align: center; padding: 64px 32px; border: 2px dashed #e5e7eb; border-radius: 16px; }
    .empty-state__icon { font-size: 48px; margin-bottom: 16px; }
    .empty-state h2 { font-size: 20px; font-weight: 700; margin: 0 0 8px; }
    .empty-state p { color: #6b7280; font-size: 14px; margin: 0 0 24px; }
    .btn { padding: 10px 22px; border-radius: 10px; font-size: 14px; font-weight: 700; cursor: pointer; border: none; font-family: inherit; text-decoration: none; display: inline-block; }
    .btn--primary { background: #1A1A1A; color: #EBC832; }
    .btn--primary:hover { background: #333; }
  `],
})
export class Workflows {}
