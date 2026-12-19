# api-gateway

Spring Cloud Gateway, single entry point on port **8080**. Routes `/ms1 ... /ms5/**` to the
matching service through Eureka (the prefix is stripped).

- Swagger UI for all services: http://localhost:8080/swagger-ui.html (dropdown at the top)
- Example: http://localhost:8080/ms1/api/hello

Start order: discovery (8761), the services, then the gateway (`mvn spring-boot:run`).
