# ADR-2: REST API Architecture with Ownership Enforcement

> **Scope**: Document decision clusters, not individual technology choices. Group related decisions that work together (e.g., "Frontend Stack" not separate ADRs for framework, styling, deployment).

- **Status:** Proposed
- **Date:** 2026-02-02
- **Feature:** rest-api
- **Context:** Need to implement a secure, scalable REST API for the Todo application that enforces user ownership of tasks. The solution must provide full CRUD operations while ensuring users can only access their own data, with proper authentication and authorization.

<!-- Significance checklist (ALL must be true to justify this ADR)
     1) Impact: Long-term consequence for architecture/platform/security?
     2) Alternatives: Multiple viable options considered with tradeoffs?
     3) Scope: Cross-cutting concern (not an isolated detail)?
     If any are false, prefer capturing as a PHR note instead of an ADR. -->

## Decision

Implement a layered REST API architecture with ownership enforcement using FastAPI, SQLModel, and JWT authentication:

- **Framework**: FastAPI for automatic documentation, validation, and async support
- **ORM**: SQLModel for database operations combining SQLAlchemy and Pydantic
- **Authentication**: JWT-based using existing authentication system
- **Ownership Enforcement**: Multi-layer approach (API, service, database levels)
- **Validation**: Pydantic schemas for request/response validation
- **Error Handling**: Standardized error responses with appropriate HTTP status codes
- **Pagination**: Built-in support for large dataset handling

## Consequences

### Positive

- Comprehensive API documentation generated automatically by FastAPI
- Strong type validation through Pydantic schemas reducing runtime errors
- Secure user isolation through multi-layer ownership enforcement
- Consistent error handling and response formats
- Good performance with async support and optimized queries
- Easy testing and maintenance with clear separation of concerns

### Negative

- Additional complexity in ownership validation logic
- More complex error handling requirements
- Learning curve for team members unfamiliar with FastAPI/SQLModel
- Potential performance overhead with multiple validation layers
- Increased dependency management complexity

## Alternatives Considered

Alternative A: GraphQL API with DataLoader pattern
- Pros: Single endpoint, flexible queries, efficient data fetching
- Cons: Steeper learning curve, more complex caching, harder to enforce ownership at field level

Alternative B: Simple REST with basic authentication
- Pros: Simpler implementation, easier to understand
- Cons: Less secure, limited validation, harder to scale

Alternative C: Microservices architecture with separate auth service
- Pros: Better scalability, service independence, clear separation
- Cons: Increased complexity, network overhead, distributed transaction challenges

Alternative D: Serverless functions with API Gateway
- Pros: Auto-scaling, pay-per-use, reduced infrastructure management
- Cons: Cold start issues, vendor lock-in, more complex state management

## References

- Feature Spec: specs/rest-api/spec.md
- Implementation Plan: specs/rest-api/plan.md
- Related ADRs: history/adr/1-jwt-auth-architecture.adr.md
- Evaluator Evidence: history/prompts/rest-api/1-rest-api-spec-created.spec.prompt.md