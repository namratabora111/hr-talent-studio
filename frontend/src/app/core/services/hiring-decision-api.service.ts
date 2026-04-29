import { inject, Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';
import { API_BASE_URL } from '../tokens/api-base-url.token';
import { HiringDecisionSynthesizeRequest, HiringDecisionSynthesizeResponse } from '../models/hiring-decision.models';

@Injectable({ providedIn: 'root' })
export class HiringDecisionApiService {
  private readonly http = inject(HttpClient);
  private readonly base = inject(API_BASE_URL);

  synthesize(req: HiringDecisionSynthesizeRequest): Observable<HiringDecisionSynthesizeResponse> {
    return this.http.post<HiringDecisionSynthesizeResponse>(`${this.base}/hiring-decision/synthesize`, req);
  }
}
