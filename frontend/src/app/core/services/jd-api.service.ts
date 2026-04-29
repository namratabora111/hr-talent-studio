import { inject, Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';
import { API_BASE_URL } from '../tokens/api-base-url.token';
import { JdOptimizeRequest, JdOptimizeResponse } from '../models/jd.models';

@Injectable({ providedIn: 'root' })
export class JdApiService {
  private readonly http = inject(HttpClient);
  private readonly base = inject(API_BASE_URL);

  optimize(request: JdOptimizeRequest): Observable<JdOptimizeResponse> {
    return this.http.post<JdOptimizeResponse>(`${this.base}/jd/optimize`, request);
  }
}
