import { Component, inject } from '@angular/core';
import { ActivatedRoute } from '@angular/router';
import { AsyncPipe, NgIf } from '@angular/common';
import { Observable, catchError, of } from 'rxjs';
import { SERVICES } from '../../core/config/api.config';
import { GatewayService } from '../../core/services/gateway.service';

// One page per microservice (fires, interventions, equipment, notifications, forests).
// The backend only exposes /api/hello for now; real screens replace this per feature.
@Component({
  selector: 'app-service-page',
  standalone: true,
  imports: [AsyncPipe, NgIf],
  template: `
    <h2>{{ service.icon }} {{ service.name }}</h2>
    <p class="muted">Called through the gateway: <code>/{{ service.key }}/api/hello</code></p>
    <div class="card" *ngIf="hello$ | async as res">
      <span [class.down]="res.error">{{ res.error ? 'Service unreachable' : res.message }}</span>
    </div>
  `,
})
export class ServicePageComponent {
  private gateway = inject(GatewayService);
  service = SERVICES.find(s => s.route === inject(ActivatedRoute).snapshot.data['route'])!;
  hello$: Observable<{ message: string; error?: boolean }> = this.gateway.hello(this.service.key).pipe(
    catchError(() => of({ message: '', error: true })),
  );
}
