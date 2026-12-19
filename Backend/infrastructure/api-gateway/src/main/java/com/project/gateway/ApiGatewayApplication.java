package com.project.gateway;

import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;
import org.springframework.cloud.client.discovery.EnableDiscoveryClient;
import org.springframework.cloud.gateway.route.RouteLocator;
import org.springframework.cloud.gateway.route.builder.RouteLocatorBuilder;
import org.springframework.context.annotation.Bean;

@SpringBootApplication
@EnableDiscoveryClient
public class ApiGatewayApplication {

    public static void main(String[] args) {
        SpringApplication.run(ApiGatewayApplication.class, args);
    }

    // lb://<Eureka service name> = resolved through Eureka and load-balanced
    @Bean
    public RouteLocator gatewayRoutes(RouteLocatorBuilder builder) {
        return builder.routes()
                .route("ms1", r -> r.path("/ms1/**").filters(f -> f.stripPrefix(1)).uri("lb://MS1-FIRE-REPORTING"))
                .route("ms2", r -> r.path("/ms2/**").filters(f -> f.stripPrefix(1)).uri("lb://MS2-VOLUNTEER-INTERVENTION"))
                .route("ms3", r -> r.path("/ms3/**").filters(f -> f.stripPrefix(1)).uri("lb://MS3-EQUIPMENT-RESOURCE"))
                .route("ms4", r -> r.path("/ms4/**").filters(f -> f.stripPrefix(1)).uri("lb://MS4-NOTIFICATION"))
                .route("ms5", r -> r.path("/ms5/**").filters(f -> f.stripPrefix(1)).uri("lb://MS5-AI-RISK-ASSESSMENT"))
                .build();
    }
}
