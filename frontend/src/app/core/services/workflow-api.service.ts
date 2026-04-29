import { inject, Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { map, Observable } from 'rxjs';
import { API_BASE_URL } from '../tokens/api-base-url.token';
import {
  MeResponse,
  TimelineEntry,
  WorkflowActionRequest,
  WorkflowActionResponse,
  WorkflowCreateRequest,
  WorkflowListResponse,
  WorkflowState,
  WorkflowSummary,
  WorkflowTimelineResponse,
} from '../models/workflow.models';

@Injectable({ providedIn: 'root' })
export class WorkflowApiService {
  private readonly http = inject(HttpClient);
  private readonly base = inject(API_BASE_URL);

  getMe(): Observable<MeResponse> {
    return this.http.get<MeResponse>(`${this.base}/me`);
  }

  createWorkflow(req: WorkflowCreateRequest = {}): Observable<WorkflowSummary> {
    return this.http.post<WorkflowSummary>(`${this.base}/workflows`, req);
  }

  listWorkflows(page = 1, pageSize = 20): Observable<WorkflowListResponse> {
    return this.http.get<WorkflowListResponse>(
      `${this.base}/workflows?page=${page}&page_size=${pageSize}`,
    );
  }

  getState(workflowId: string): Observable<WorkflowState> {
    return this.http.get<WorkflowState>(`${this.base}/workflows/${workflowId}/state`);
  }

  postAction(
    workflowId: string,
    action: WorkflowActionRequest,
  ): Observable<WorkflowActionResponse> {
    return this.http.post<WorkflowActionResponse>(
      `${this.base}/workflows/${workflowId}/actions`,
      action,
    );
  }

  getTimeline(workflowId: string): Observable<TimelineEntry[]> {
    return this.http
      .get<WorkflowTimelineResponse>(`${this.base}/workflows/${workflowId}/timeline`)
      .pipe(map(r => r.events));
  }

  downloadExport(workflowId: string, format: 'csv' | 'pdf'): Observable<void> {
    const file = format === 'csv' ? 'shortlist.csv' : 'report.pdf';
    const url = `${this.base}/workflows/${workflowId}/exports/${file}`;
    return new Observable<void>(obs => {
      fetch(url, {
        headers: { 'X-Actor-Id': 'demo-recruiter', 'X-Actor-Role': 'recruiter' },
      })
        .then(res => res.blob())
        .then(blob => {
          const a = document.createElement('a');
          a.href = URL.createObjectURL(blob);
          a.download = file;
          a.click();
          URL.revokeObjectURL(a.href);
          obs.next();
          obs.complete();
        })
        .catch(err => obs.error(err));
    });
  }
}
