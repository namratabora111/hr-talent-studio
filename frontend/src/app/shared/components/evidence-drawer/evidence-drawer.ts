import { Component, input, output, signal } from '@angular/core';
import { EvidenceRef } from '../../../core/models/common.models';
import { WorkflowTimelineEvent } from '../../../core/models/workflow.models';
import { AuditTimeline } from '../audit-timeline/audit-timeline';

type DrawerTab = 'evidence' | 'timeline';

@Component({
  selector: 'app-evidence-drawer',
  imports: [AuditTimeline],
  template: `
    <aside class="drawer" [class.drawer--open]="open()" role="complementary" aria-label="Evidence and timeline">
      <div class="drawer__header">
        <div class="drawer__tabs" role="tablist">
          @for (tab of tabs; track tab.id) {
            <button
              class="drawer__tab"
              [class.drawer__tab--active]="activeTab() === tab.id"
              role="tab"
              [attr.aria-selected]="activeTab() === tab.id"
              (click)="setTab(tab.id)"
              type="button"
            >{{ tab.label }}</button>
          }
        </div>
        <button class="drawer__close" (click)="closed.emit()" type="button" aria-label="Close drawer">✕</button>
      </div>

      <div class="drawer__body">
        @if (activeTab() === 'evidence') {
          <div role="tabpanel" aria-label="Evidence citations">
            @if (!evidence().length) {
              <p class="drawer__empty">No evidence available yet. Run an AI action first.</p>
            }
            @for (ref of evidence(); track ref.source + ref.locator) {
              <div class="evidence-item">
                <span class="evidence-item__source">{{ ref.source }}</span>
                @if (ref.locator) {
                  <span class="evidence-item__locator">{{ ref.locator }}</span>
                }
                @if (ref.snippet) {
                  <blockquote class="evidence-item__snippet">"{{ ref.snippet }}"</blockquote>
                }
              </div>
            }
          </div>
        }

        @if (activeTab() === 'timeline') {
          <div role="tabpanel" aria-label="Audit timeline">
            <app-audit-timeline [events]="timeline()" />
          </div>
        }
      </div>
    </aside>
  `,
  styles: [`
    .drawer {
      width: 320px; flex-shrink: 0;
      background: #fff; border-left: 1px solid #e5e7eb;
      display: flex; flex-direction: column;
      transition: width 0.2s ease;
      overflow: hidden;
    }
    .drawer--open { width: 320px; }
    .drawer__header {
      display: flex; align-items: center; justify-content: space-between;
      padding: 12px 16px; border-bottom: 1px solid #e5e7eb; gap: 8px;
    }
    .drawer__tabs { display: flex; gap: 4px; }
    .drawer__tab {
      padding: 6px 12px; border-radius: 8px; border: none;
      font-size: 13px; font-weight: 600; cursor: pointer;
      background: #f3f4f6; color: #6b7280; transition: all 0.15s;
      font-family: inherit;
    }
    .drawer__tab--active { background: #1A1A1A; color: #EBC832; }
    .drawer__close {
      background: none; border: none; color: #9ca3af;
      font-size: 16px; cursor: pointer; padding: 4px; line-height: 1;
    }
    .drawer__close:hover { color: #374151; }
    .drawer__body { flex: 1; overflow-y: auto; padding: 16px; }
    .drawer__empty { color: #9ca3af; font-size: 13px; text-align: center; padding: 32px 0; }
    .evidence-item { margin-bottom: 16px; padding-bottom: 16px; border-bottom: 1px solid #f3f4f6; }
    .evidence-item:last-child { border-bottom: none; }
    .evidence-item__source {
      display: inline-block; background: #f3f4f6; color: #374151;
      padding: 2px 8px; border-radius: 4px; font-size: 11px; font-weight: 700;
      text-transform: uppercase; letter-spacing: 0.04em; margin-bottom: 4px;
    }
    .evidence-item__locator { display: block; font-size: 12px; color: #6b7280; margin: 2px 0; }
    .evidence-item__snippet {
      margin: 6px 0 0; padding: 8px 12px;
      background: #f9fafb; border-left: 3px solid #EBC832;
      font-size: 13px; color: #374151; line-height: 1.5; border-radius: 0 6px 6px 0;
    }
  `],
})
export class EvidenceDrawer {
  readonly open = input(true);
  readonly evidence = input<EvidenceRef[]>([]);
  readonly timeline = input<WorkflowTimelineEvent[]>([]);
  readonly closed = output<void>();

  protected activeTab = signal<DrawerTab>('evidence');
  protected readonly tabs: { id: DrawerTab; label: string }[] = [
    { id: 'evidence', label: 'Evidence' },
    { id: 'timeline', label: 'Timeline' },
  ];

  protected setTab(tab: DrawerTab): void {
    this.activeTab.set(tab);
  }
}
