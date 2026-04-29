import { inject, Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';
import { API_BASE_URL } from '../tokens/api-base-url.token';
import {
  ScreeningJobAcceptedResponse,
  ScreeningJobStatusResponse,
  ScreeningRunRequest,
} from '../models/screening.models';

@Injectable({ providedIn: 'root' })
export class ScreeningApiService {
  private readonly http = inject(HttpClient);
  private readonly base = inject(API_BASE_URL);

  run(request: ScreeningRunRequest): Observable<ScreeningJobAcceptedResponse> {
    return this.http.post<ScreeningJobAcceptedResponse>(`${this.base}/screening/run`, request);
  }

  getJobStatus(jobId: string): Observable<ScreeningJobStatusResponse> {
    return this.http.get<ScreeningJobStatusResponse>(`${this.base}/screening/${jobId}`);
  }
}
