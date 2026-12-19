// The frontend only talks to the API Gateway, never to the microservice ports.
export const GATEWAY_URL = 'http://localhost:8080';
export const SWAGGER_URL = `${GATEWAY_URL}/swagger-ui.html`;
export const GRAFANA_URL = 'http://localhost:3000';

export interface ServiceInfo {
  key: string;      // gateway route prefix: /<key>/**
  name: string;
  route: string;    // frontend route
  icon: string;
}

export const SERVICES: ServiceInfo[] = [
  { key: 'ms1', name: 'Fire Reporting', route: 'fires', icon: '🔥' },
  { key: 'ms2', name: 'Volunteer & Intervention', route: 'interventions', icon: '🚒' },
  { key: 'ms3', name: 'Equipment & Resource', route: 'equipment', icon: '🧰' },
  { key: 'ms4', name: 'Notification & Dispatch', route: 'notifications', icon: '🔔' },
  { key: 'ms5', name: 'AI Risk Assessment', route: 'forests', icon: '🌲' },
];
