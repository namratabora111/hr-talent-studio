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
          import('./features/interview-kit/interview-kit').then(m => m.InterviewKit),
      },
      {
        path: 'hiring-decision',
        loadComponent: () =>
          import('./features/hiring-decision/hiring-decision').then(m => m.HiringDecision),
      },
      {
        path: 'onboarding',
        loadComponent: () =>
          import('./features/onboarding/onboarding').then(m => m.Onboarding),
      },
    ],
  },
  { path: '**', redirectTo: '/workflows' },
];
