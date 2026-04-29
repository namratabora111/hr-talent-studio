import { Component, input } from '@angular/core';

@Component({
  selector: 'app-stage-stub',
  template: `
    <div class="stub">
      <div class="stub__icon">🔧</div>
      <h2 class="stub__title">{{ stageName() }}</h2>
      <p class="stub__desc">
        This stage will be available once the backend contract for
        <strong>{{ stageName() }}</strong> is finalised and the backend agent delivers
        the endpoint.
      </p>
      <div class="stub__tag">Sprint 2–3 deliverable</div>
    </div>
  `,
  styles: [`
    .stub {
      display: flex; flex-direction: column; align-items: center; justify-content: center;
      flex: 1; text-align: center; padding: 64px 32px;
    }
    .stub__icon { font-size: 48px; margin-bottom: 20px; }
    .stub__title { font-size: 24px; font-weight: 700; margin: 0 0 10px; }
    .stub__desc { color: #6b7280; font-size: 15px; max-width: 400px; line-height: 1.6; margin: 0 0 20px; }
    .stub__tag { background: #f3f4f6; color: #6b7280; padding: 5px 14px; border-radius: 20px; font-size: 12px; font-weight: 600; }
  `],
})
export class StageStub {
  readonly stageName = input('Stage');
}
