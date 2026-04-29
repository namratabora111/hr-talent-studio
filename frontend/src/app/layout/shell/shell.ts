import { Component, computed, inject, OnInit, signal } from '@angular/core';
import { ActivatedRoute, RouterOutlet } from '@angular/router';
import { ContextHeader } from '../context-header/context-header';
import { StageNav } from '../stage-nav/stage-nav';
import { WorkflowApiService } from '../../core/services/workflow-api.service';
import { StageState, WorkflowState } from '../../core/models/workflow.models';
import { Stage, StageStatus } from '../../core/models/common.models';

const STAGE_ORDER: Stage[] = [
  'jd_optimize', 'screening', 'interview_kit', 'hiring_decision', 'onboarding',
];

const STAGE_LABELS: Record<Stage, string> = {
  jd_optimize: 'JD Optimizer',
  screening: 'Screening',
  interview_kit: 'Interview Kit',
  hiring_decision: 'Hiring Decision',
  onboarding: 'Onboarding',
};

const STAGE_ROUTES: Record<Stage, string> = {
  jd_optimize: 'jd',
  screening: 'screening',
  interview_kit: 'interview-kit',
  hiring_decision: 'hiring-decision',
  onboarding: 'onboarding',
};

@Component({
  selector: 'app-shell',
  imports: [RouterOutlet, ContextHeader, StageNav],
  template: `
    <div class="shell">
      <app-context-header
        [roleTitle]="workflowState()?.workflow?.role_title ?? ''"
        [requisitionId]="workflowState()?.workflow?.requisition_id ?? ''"
        [currentStage]="currentStageLabel()"
        [stageStatus]="currentStageStatus()"
        [lastUpdated]="lastUpdated()"
      />
      <div class="shell__body">
        <app-stage-nav [stages]="navItems()" />
        <main class="shell__main" id="main-content" tabindex="-1">
          <router-outlet />
        </main>
      </div>
    </div>
  `,
  styles: [`
    .shell { display: flex; flex-direction: column; height: 100vh; overflow: hidden; }
    .shell__body { display: flex; flex: 1; overflow: hidden; }
    .shell__main { flex: 1; overflow-y: auto; display: flex; flex-direction: column; }
  `],
})
export class Shell implements OnInit {
  private readonly route = inject(ActivatedRoute);
  private readonly workflowApi = inject(WorkflowApiService);

  protected workflowState = signal<WorkflowState | null>(null);
  protected workflowId = signal<string>('');
  protected currentStagePath = signal<string>('jd');

  protected lastUpdated = signal<string>('');

  protected navItems = computed(() => {
    const state = this.workflowState();
    const wfId = this.workflowId();
    return STAGE_ORDER.map((stage, idx) => {
      const stageState = state?.stages.find(s => s.stage === stage);
      const prevDone = idx === 0 || state?.stages
        .slice(0, idx)
        .some(s => s.stage === STAGE_ORDER[idx - 1] && ['approved', 'done'].includes(s.status));
      const status: StageStatus | 'locked' = stageState?.status ?? (prevDone ? 'pending' : 'locked');
      return {
        id: stage,
        label: STAGE_LABELS[stage],
        route: `/workflows/${wfId}/${STAGE_ROUTES[stage]}`,
        status,
        icon: '',
      };
    });
  });

  protected currentStageLabel = computed(() => {
    const path = this.currentStagePath();
    const stage = Object.entries(STAGE_ROUTES).find(([, r]) => r === path)?.[0] as Stage | undefined;
    return stage ? STAGE_LABELS[stage] : '';
  });

  protected currentStageStatus = computed((): StageStatus | '' => {
    const path = this.currentStagePath();
    const stage = Object.entries(STAGE_ROUTES).find(([, r]) => r === path)?.[0] as Stage | undefined;
    if (!stage) return '';
    return this.workflowState()?.stages.find(s => s.stage === stage)?.status ?? '';
  });

  ngOnInit(): void {
    this.route.paramMap.subscribe(params => {
      const id = params.get('id') ?? 'demo';
      this.workflowId.set(id);
      this.loadWorkflowState(id);
    });
    this.route.firstChild?.url.subscribe(segments => {
      if (segments.length) this.currentStagePath.set(segments[0].path);
    });
  }

  private loadWorkflowState(id: string): void {
    this.workflowApi.getState(id).subscribe({
      next: state => {
        this.workflowState.set(state);
        const ts = state.stages.reduce((latest: string, s: StageState) => {
          return s.last_action_at && s.last_action_at > latest ? s.last_action_at : latest;
        }, '');
        if (ts) this.lastUpdated.set(new Date(ts).toLocaleTimeString());
      },
      error: () => {
        // Backend not yet available — stub state so nav is still useful
        this.workflowState.set({
          workflow: {
            workflow_id: id,
            role_title: 'Demo Role',
            created_at: new Date().toISOString(),
            updated_at: new Date().toISOString(),
          },
          stages: [],
        });
      },
    });
  }
}
