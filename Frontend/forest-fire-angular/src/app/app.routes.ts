import { Routes } from '@angular/router';
import { DashboardComponent } from './features/dashboard/dashboard.component';
import { ServicePageComponent } from './features/service-page/service-page.component';

export const routes: Routes = [
  { path: '', component: DashboardComponent },
  { path: 'fires', component: ServicePageComponent, data: { route: 'fires' } },
  { path: 'interventions', component: ServicePageComponent, data: { route: 'interventions' } },
  { path: 'equipment', component: ServicePageComponent, data: { route: 'equipment' } },
  { path: 'notifications', component: ServicePageComponent, data: { route: 'notifications' } },
  { path: 'forests', component: ServicePageComponent, data: { route: 'forests' } },
  { path: '**', redirectTo: '' },
];
