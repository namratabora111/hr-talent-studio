import { inject, Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';
import { API_BASE_URL } from '../tokens/api-base-url.token';
import {
  WorkflowActionRequest,
  WorkflowActionResponse,
  WorkflowState,
  WorkflowTimelineEvent,
} from '../models/workflow.models';

@Injectable({ providedIn: 'root' })
export class WorkflowApiService {
  private readonly http = inject(HttpClient);
  private readonly base = inject(API_BASE_URL);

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

  getTimeline(workflowId: string): Observable<WorkflowTimelineEvent[]> {
    return this.http.get<WorkflowTimelineEvent[]>(
      `${this.base}/workflows/${workflowId}/timeline`,
    );
  }

  getExportUrl(workflowId: string, format: 'csv' | 'pdf'): string {
    const file = format === 'csv' ? 'shortlist.csv' : 'report.pdf';
    return `${this.base}/workflows/${workflowId}/exports/${file}`;
  }
}
