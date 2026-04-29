import { inject, Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';
import { API_BASE_URL } from '../tokens/api-base-url.token';
import { OnboardingGenerateRequest, OnboardingGenerateResponse } from '../models/onboarding.models';

@Injectable({ providedIn: 'root' })
export class OnboardingApiService {
  private readonly http = inject(HttpClient);
  private readonly base = inject(API_BASE_URL);

  generate(req: OnboardingGenerateRequest): Observable<OnboardingGenerateResponse> {
    return this.http.post<OnboardingGenerateResponse>(`${this.base}/onboarding/generate`, req);
  }
}
