import { Component, OnInit, inject } from '@angular/core';
import { NgFor, NgClass } from '@angular/common';
import { RouterLink } from '@angular/router';
import { GRAFANA_URL, SERVICES, SWAGGER_URL } from '../../core/config/api.config';
import { GatewayService } from '../../core/services/gateway.service';

interface Row { key: string; name: string; icon: string; route: string; status: string; message: string; }

@Component({
  selector: 'app-dashboard',
  standalone: true,
  imports: [NgFor, NgClass, RouterLink],
  template: `
    <h2>Services status</h2>
    <p class="muted">Everything below is fetched through the API Gateway.</p>
    <div class="grid">
      <a class="card" *ngFor="let r of rows" [routerLink]="['/', r.route]">
        <h3>{{ r.icon }} {{ r.name }}</h3>
        <span class="badge" [ngClass]="r.status.toLowerCase()">{{ r.status }}</span>
        <p>{{ r.message }}</p>
      </a>
    </div>
    <p class="links">
      <a [href]="swagger" target="_blank">Swagger (all services)</a>
      <a [href]="grafana" target="_blank">Grafana</a>
    </p>
  `,
})
export class DashboardComponent implements OnInit {
  private gateway = inject(GatewayService);
  swagger = SWAGGER_URL;
  grafana = GRAFANA_URL;
  rows: Row[] = SERVICES.map(s => ({ ...s, status: '...', message: '' }));

  ngOnInit() {
    this.rows.forEach(r => {
      this.gateway.health(r.key).subscribe({
        next: h => (r.status = h.status),
        error: () => (r.status = 'DOWN'),
      });
      this.gateway.hello(r.key).subscribe({
        next: h => (r.message = h.message),
        error: () => (r.message = 'No response from the gateway'),
      });
    });
  }
}
