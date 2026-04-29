import { TestBed } from '@angular/core/testing';
import { By } from '@angular/platform-browser';
import { Component } from '@angular/core';
import { ReasonCaptureDialog, ReasonCaptureResult } from './reason-capture-dialog';

@Component({
  imports: [ReasonCaptureDialog],
  template: `
    <app-reason-capture-dialog
      [open]="open"
      [action]="action"
      (confirmed)="onConfirmed($event)"
      (cancelled)="onCancelled()"
    />
  `,
})
class TestHost {
  open = false;
  action: 'reject' | 'override' = 'reject';
  confirmed: ReasonCaptureResult | null = null;
  cancelled = false;
  onConfirmed(r: ReasonCaptureResult): void { this.confirmed = r; }
  onCancelled(): void { this.cancelled = true; }
}

describe('ReasonCaptureDialog', () => {
  beforeEach(async () => {
    await TestBed.configureTestingModule({ imports: [TestHost] }).compileComponents();
  });

  it('should not render when closed', () => {
    const fixture = TestBed.createComponent(TestHost);
    fixture.detectChanges();
    const dialog = fixture.debugElement.query(By.css('.dialog'));
    expect(dialog).toBeNull();
  });

  it('should render the dialog when open', () => {
    const fixture = TestBed.createComponent(TestHost);
    fixture.componentInstance.open = true;
    fixture.detectChanges();
    const dialog = fixture.debugElement.query(By.css('.dialog'));
    expect(dialog).toBeTruthy();
  });

  it('should emit cancelled when Cancel button is clicked', async () => {
    const fixture = TestBed.createComponent(TestHost);
    fixture.componentInstance.open = true;
    fixture.detectChanges();
    const cancelBtn = fixture.debugElement.query(By.css('.btn--ghost'));
    cancelBtn.nativeElement.click();
    fixture.detectChanges();
    expect(fixture.componentInstance.cancelled).toBe(true);
  });

  it('should not emit confirmed when reason is empty', async () => {
    const fixture = TestBed.createComponent(TestHost);
    fixture.componentInstance.open = true;
    fixture.detectChanges();
    const submitBtn = fixture.debugElement.query(By.css('.btn--primary'));
    expect(submitBtn.nativeElement.disabled).toBe(true);
  });

  it('should emit confirmed with reason when form is filled', async () => {
    const fixture = TestBed.createComponent(TestHost);
    fixture.componentInstance.open = true;
    fixture.componentInstance.action = 'reject';
    fixture.detectChanges();

    const textarea = fixture.debugElement.query(By.css('textarea'));
    textarea.nativeElement.value = 'Invalid criterion';
    textarea.nativeElement.dispatchEvent(new Event('input'));
    fixture.detectChanges();

    const submitBtn = fixture.debugElement.query(By.css('.btn--primary'));
    submitBtn.nativeElement.click();
    await fixture.whenStable();

    expect(fixture.componentInstance.confirmed).toEqual({
      action: 'reject',
      reason: 'Invalid criterion',
    });
  });
});
