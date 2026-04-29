import { Routes } from '@angular/router';

export const routes: Routes = [
  { path: '', redirectTo: '/workflows', pathMatch: 'full' },
  {
    path: 'workflows',
    loadComponent: () => import('./features/workflows/workflows').then(m => m.Workflows),
  },
  {
    path: 'workflows/:id',
    loadComponent: () => import('./layout/shell/shell').then(m => m.Shell),
    children: [
      { path: '', redirectTo: 'jd', pathMatch: 'full' },
      {
        path: 'jd',
        loadComponent: () =>
          import('./features/jd-optimizer/jd-optimizer').then(m => m.JdOptimizer),
      },
      {
        path: 'screening',
        loadComponent: () =>
          import('./features/screening/screening').then(m => m.Screening),
      },
      {
        path: 'interview-kit',
        loadComponent: () =>
          import('./features/stage-stub/stage-stub').then(m => m.StageStub),
        data: { stageName: 'Interview Kit' },
      },
      {
        path: 'hiring-decision',
        loadComponent: () =>
          import('./features/stage-stub/stage-stub').then(m => m.StageStub),
        data: { stageName: 'Hiring Decision' },
      },
      {
        path: 'onboarding',
        loadComponent: () =>
          import('./features/stage-stub/stage-stub').then(m => m.StageStub),
        data: { stageName: 'Onboarding' },
      },
    ],
  },
  { path: '**', redirectTo: '/workflows' },
];
