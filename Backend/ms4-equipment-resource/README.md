# MS4 — Equipment & Resource Management

**Responsable :** Étudiant 4  
**Base de données :** PostgreSQL (`equipment_db`)  
**Package :** `com.project.equipment`  
**Framework :** Spring Boot 3.x  

## Description

MS4 gère le cycle de vie des équipements de lutte contre les incendies, les véhicules d'intervention, l'affectation des ressources aux interventions et le suivi de la maintenance.

## Entités principales

| Entité | Description |
|---|---|
| `Equipment` | Matériel de lutte (pompes, lances, tronçonneuses, radios…) |
| `Vehicle` | Véhicules d'intervention (camions-citernes, 4x4, hélicoptères…) |
| `ResourceAssignment` | Affectation d'un équipement ou véhicule à une intervention |
| `MaintenanceRecord` | Historique de maintenance et inspections |

## Événements publiés

- `RESOURCE_ASSIGNED` → MS5
- `MAINTENANCE_OVERDUE` → MS5

## Communications synchrones

- MS4 → MS2 : vérifier une intervention (`GET /internal/interventions/{id}`)
- MS2 → MS4 : consulter les ressources disponibles (`GET /internal/resources/available`)

## Structure des packages

```
com.project.equipment/
├── controller/
├── service/
├── repository/
├── entity/
├── dto/request/
├── dto/response/
├── mapper/
├── client/
├── event/publisher/
├── config/
└── exception/
```
