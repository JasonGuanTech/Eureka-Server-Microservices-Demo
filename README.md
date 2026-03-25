# Eureka Server Microservices Demo

This is a Spring Boot + Spring Cloud Netflix Eureka microservices demo project. It includes four modules: a service registry, an API Gateway, a user service, and an account service.

## 1. Project Modules And Features

### Module Structure

- `photoappdiscoveryservice`: Eureka Server (service registry)
- `api-gateway`: Spring Cloud Gateway (single entry point)
- `photoapp-apiusers`: User service (user creation, health checks, in-memory H2 database)
- `photoappapi-accountmanagement`: Account service (health check)

### Main Features

1. Service registration and discovery
- `users-ws` and `account-ws` automatically register with Eureka after startup.
- The Gateway calls services by logical service name (`lb://...`) instead of fixed host/port.

2. Gateway routing and forwarding
- Explicit route: `/users/status/check` -> `lb://USERS-WS`
- H2 console path rewrite: `/users-ws/h2/**` -> `/h2/**` on a `users-ws` instance
- Discovery Locator is enabled, so dynamic service-name-based routing is available (lowercase service id).

3. User service capabilities (`photoapp-apiusers`)
- `GET /users/status/check`: Returns the current instance port
- `GET /users/whoami`: Returns the requester IP
- `POST /users`: Creates a user (with request validation)
- Uses H2 in-memory DB + Spring Data JPA for persistence
- Uses `BCryptPasswordEncoder` to store encrypted passwords

4. Account service capabilities (`photoappapi-accountmanagement`)
- `GET /account/status/check`: Service health check

5. Dynamic-port and multi-instance friendly
- Both `users-ws` and `account-ws` run on random ports (`server.port=0` or `${PORT:0}`)
- `users-ws` uses random instance IDs for clean multi-instance registration

## 2. Tech Stack

- Java 17
- Spring Boot 3.5.7
- Spring Cloud 2025.0.0
- Spring Cloud Gateway (WebFlux)
- Spring Security
- Spring Data JPA
- Eureka Server / Eureka Client
- H2 Database
- Maven Wrapper (`./mvnw`)

## 3. How To Run

Recommended startup order:

1. `photoappdiscoveryservice`
2. `photoapp-apiusers`
3. `photoappapi-accountmanagement`
4. `api-gateway`

### 3.1 Start Discovery Service

```bash
cd photoappdiscoveryservice
./mvnw spring-boot:run
```

- Eureka URL: `http://localhost:8010`
- Dashboard: `http://localhost:8010/`

### 3.2 Start Users Service

```bash
cd photoapp-apiusers
./mvnw spring-boot:run
```

### 3.3 Start Account Service

```bash
cd photoappapi-accountmanagement
./mvnw spring-boot:run
```

### 3.4 Start API Gateway

```bash
cd api-gateway
./mvnw spring-boot:run
```

- Gateway URL: `http://localhost:8082`

## 4. Postman Testing Guide

## 4.1 Recommended Environment Variables

Create a Postman environment and configure:

- `gateway_base_url = http://localhost:8082`
- `eureka_base_url = http://localhost:8010`

## 4.2 Test Eureka Registry

1. List registered applications
- `GET {{eureka_base_url}}/eureka/apps`
- Expected: You should see registered instances such as `USERS-WS`, `ACCOUNT-WS`, and `API-GATEWAY` after services are up.

2. Check on web dashboard
- Open in browser: `http://localhost:8010`
- Expected: The "Instances currently registered with Eureka" section shows running instances.

## 4.3 Test Gateway To Users Routes

1. User service health check (through Gateway)
- `GET {{gateway_base_url}}/users/status/check`
- Expected: Returns `Working on port...`

2. Check caller IP (through Gateway)
- `GET {{gateway_base_url}}/users/whoami`
- Expected: Returns `remoteAddr=...`

3. Create user (through Gateway)
- `POST {{gateway_base_url}}/users`
- Headers:
  - `Content-Type: application/json`
- Body:

```json
{
  "firstName": "Yanbo",
  "lastName": "Mac",
  "email": "yanbo@example.com",
  "password": "Passw0rd88"
}
```

- Expected: `201 Created`
- Response example:

```json
{
  "firstName": "Yanbo",
  "lastName": "Mac",
  "email": "yanbo@example.com",
  "userId": "..."
}
```

## 4.4 Test Account Service (Dynamic Route Via Gateway)

Because Discovery Locator is enabled with lowercase service ids, you can call:

- `GET {{gateway_base_url}}/account-ws/account/status/check`
- Expected: `Working...`

## 4.5 Test H2 Console Routing

Gateway path rewrite is already configured:

- Open in browser: `http://localhost:8082/users-ws/h2`
- Default JDBC URL: `jdbc:h2:mem:testdb`
- Username: `sa`
- Password: leave empty

## 4.6 Common Issues (When Postman Tests Fail)

1. `403 Forbidden` (Users endpoints)
- The Users service security rule allows `/users/**` only from the configured `gateway.ip`.
- Current config in `photoapp-apiusers/src/main/resources/application.properties`:
  - `gateway.ip=192.168.1.180`
- If this does not match your local machine/network, change it to your local IP (or temporarily `127.0.0.1`) and restart `users-ws`.

2. `503 Service Unavailable` (Gateway forwarding fails)
- Target service is not registered in Eureka or not fully started yet.
- Verify instances in `http://localhost:8010` first.

3. `400 Bad Request` on user creation
- Check validation constraints:
- `firstName`/`lastName` must be at least 2 chars
- `password` must be 8-16 chars
- `email` must be a valid email format

## 5. Eureka Characteristics In This Project

1. Decentralized service discovery (client-side discovery)
- Services actively register themselves to Eureka at startup, and callers resolve instances by service name rather than fixed IP/port.

2. Friendly to dynamic ports
- Services can run on random ports, while Eureka tracks real instance addresses and Gateway forwards by service name.

3. Seamless integration with Gateway
- `lb://USERS-WS` demonstrates logical service-name routing and hides changing instance addresses.

4. Multi-instance scalability
- After multiple instances of the same service are registered, Gateway can distribute calls via service discovery.

5. Good operational visibility
- Eureka Dashboard makes it easy to inspect online instances, service names, and statuses.

## 6. Current Limitations And Improvement Ideas

1. Authentication flow is incomplete
- `successfulAuthentication(...)` in custom `AuthenticationFilter` is currently empty, so no token is returned yet.

2. Gateway-to-service access control should be environment-based
- `gateway.ip` is currently hard-coded style; it should be externalized per environment (dev/test/prod).

3. Missing unified error responses and API docs
- Add global exception handling (`@ControllerAdvice`) and OpenAPI/Swagger.

## 7. Key File References

- Eureka Server bootstrap class: `photoappdiscoveryservice/src/main/java/com/appsdeveloperblog/photoapp/discovery/photoappdiscoveryservice/PhotoappdiscoveryserviceApplication.java`
- Gateway config: `api-gateway/src/main/resources/application.properties`
- Users controller: `photoapp-apiusers/src/main/java/com/appdeveloperblog/photoapp/api/users/photoapp_apiusers/users/ui/controllers/UserController.java`
- Users security config: `photoapp-apiusers/src/main/java/com/appdeveloperblog/photoapp/api/users/photoapp_apiusers/users/security/WebSecurity.java`
- Account controller: `photoappapi-accountmanagement/src/main/java/com/appdeveloperblog/photoapp/api/account/photoappapi_accountmanagement/ui/controllers/AccountController.java`
# Eureka-Server-Microservices-Demo
