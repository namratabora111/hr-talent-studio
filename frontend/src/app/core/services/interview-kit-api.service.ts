import { inject, Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';
import { API_BASE_URL } from '../tokens/api-base-url.token';
import { InterviewKitGenerateRequest, InterviewKitGenerateResponse } from '../models/interview-kit.models';

@Injectable({ providedIn: 'root' })
export class InterviewKitApiService {
  private readonly http = inject(HttpClient);
  private readonly base = inject(API_BASE_URL);

  generate(req: InterviewKitGenerateRequest): Observable<InterviewKitGenerateResponse> {
    return this.http.post<InterviewKitGenerateResponse>(`${this.base}/interview-kit/generate`, req);
  }
}
