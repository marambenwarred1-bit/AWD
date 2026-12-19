import { HttpClient } from '@angular/common/http';
import { Injectable, inject } from '@angular/core';
import { Observable } from 'rxjs';
import { GATEWAY_URL } from '../config/api.config';

export interface HelloResponse { message: string; }
export interface HealthResponse { status: string; }

@Injectable({ providedIn: 'root' })
export class GatewayService {
  private http = inject(HttpClient);

  hello(key: string): Observable<HelloResponse> {
    return this.http.get<HelloResponse>(`${GATEWAY_URL}/${key}/api/hello`);
  }

  health(key: string): Observable<HealthResponse> {
    return this.http.get<HealthResponse>(`${GATEWAY_URL}/${key}/actuator/health`);
  }
}
