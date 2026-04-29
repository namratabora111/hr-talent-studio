import { TestBed } from '@angular/core/testing';
import { By } from '@angular/platform-browser';
import { Component } from '@angular/core';
import { DecisionPanel, DecisionEvent } from './decision-panel';

@Component({
  imports: [DecisionPanel],
  template: `
    <app-decision-panel
      stageLabel="JD Optimizer"
      [disabled]="disabled"
      (decision)="onDecision($event)"
    />
  `,
})
class TestHost {
  disabled = false;
  lastDecision: DecisionEvent | null = null;
  onDecision(e: DecisionEvent): void { this.lastDecision = e; }
}

describe('DecisionPanel', () => {
  beforeEach(async () => {
    await TestBed.configureTestingModule({ imports: [TestHost] }).compileComponents();
  });

  it('should render all decision controls', () => {
    const fixture = TestBed.createComponent(TestHost);
    fixture.detectChanges();
    const buttons = fixture.debugElement.queryAll(By.css('.ctrl'));
    expect(buttons.length).toBe(6);
  });

  it('should emit approve without dialog', () => {
    const fixture = TestBed.createComponent(TestHost);
    fixture.detectChanges();
    const acceptBtn = fixture.debugElement.query(By.css('.ctrl--accept'));
    acceptBtn.nativeElement.click();
    fixture.detectChanges();
    expect(fixture.componentInstance.lastDecision?.action).toBe('approve');
    expect(fixture.componentInstance.lastDecision?.reason).toBeUndefined();
  });

  it('should open reason dialog on Reject click', () => {
    const fixture = TestBed.createComponent(TestHost);
    fixture.detectChanges();
    const rejectBtn = fixture.debugElement.query(By.css('.ctrl--reject'));
    rejectBtn.nativeElement.click();
    fixture.detectChanges();
    const dialog = fixture.debugElement.query(By.css('.dialog'));
    expect(dialog).toBeTruthy();
  });

  it('should open reason dialog on Override click', () => {
    const fixture = TestBed.createComponent(TestHost);
    fixture.detectChanges();
    const overrideBtn = fixture.debugElement.query(By.css('.ctrl--override'));
    overrideBtn.nativeElement.click();
    fixture.detectChanges();
    const dialog = fixture.debugElement.query(By.css('.dialog'));
    expect(dialog).toBeTruthy();
  });

  it('should disable all buttons when disabled=true', () => {
    const fixture = TestBed.createComponent(TestHost);
    fixture.componentInstance.disabled = true;
    fixture.detectChanges();
    const buttons = fixture.debugElement.queryAll(By.css('.ctrl'));
    buttons.forEach(btn => {
      expect(btn.nativeElement.disabled).toBe(true);
    });
  });
});
