# ADR-1: JWT-Based Authentication Architecture

> **Scope**: Document decision clusters, not individual technology choices. Group related decisions that work together (e.g., "Frontend Stack" not separate ADRs for framework, styling, deployment).

- **Status:** Proposed
- **Date:** 2026-02-02
- **Feature:** auth
- **Context:** Need to implement secure authentication and authorization across the system to protect user data and prevent unauthorized access. The solution must work seamlessly between the Next.js frontend and FastAPI backend while ensuring user isolation and security compliance.

<!-- Significance checklist (ALL must be true to justify this ADR)
     1) Impact: Long-term consequence for architecture/platform/security?
     2) Alternatives: Multiple viable options considered with tradeoffs?
     3) Scope: Cross-cutting concern (not an isolated detail)?
     If any are false, prefer capturing as a PHR note instead of an ADR. -->

## Decision

Implement JWT-based authentication using Better Auth for token issuance on the frontend and FastAPI middleware for token validation on the backend, with shared JWT secret strategy for secure communication:

- **Frontend Auth**: Better Auth library for JWT token issuance and management
- **Token Format**: Standard JWT with user ID, expiration, and user claims
- **Backend Validation**: FastAPI middleware to verify JWT tokens using shared secret
- **User Isolation**: Enforce user_id matching between token and URL parameters
- **Shared Secret**: Same JWT secret used by both frontend and backend for signing/validation
- **Token Storage**: Secure storage of JWT in httpOnly cookies or secure localStorage
- **Middleware Strategy**: Centralized authentication middleware for all protected routes

## Consequences

### Positive

- Stateless authentication reduces server-side session management overhead
- Seamless integration between frontend and backend with shared secret strategy
- Strong user isolation through user_id validation preventing cross-user data access
- Scalable authentication that works across distributed services
- Industry-standard JWT tokens with wide ecosystem support
- Clear separation of concerns with centralized authentication middleware

### Negative

- JWT tokens are larger than session identifiers, increasing network payload
- No ability to invalidate individual tokens before expiration (unless using revocation lists)
- Complexity in token refresh and rotation mechanisms
- Potential security risks if JWT secret is compromised
- Need for careful token storage and transmission security measures
- Increased complexity in managing token expiration and renewal

## Alternatives Considered

Alternative A: Session-based authentication with server-side storage (Redis/Database)
- Pros: Server-controlled session lifecycle, easy to invalidate sessions, smaller tokens
- Cons: Increased server state management, scaling complexity, potential single point of failure

Alternative B: OAuth 2.0 with external providers (Google, GitHub, etc.)
- Pros: Leverages established identity providers, reduced password management burden
- Cons: Vendor lock-in to external providers, less control over user data, additional complexity

Alternative C: Custom token-based authentication without JWT standards
- Pros: Tailored to specific application needs, potentially smaller tokens
- Cons: Reinventing security standards, reduced interoperability, potential security vulnerabilities

Alternative D: API key-based authentication for user identification
- Pros: Simple implementation, familiar pattern for developers
- Cons: Keys typically don't expire automatically, harder to manage user-specific access

## References

- Feature Spec: specs/auth/spec.md
- Implementation Plan: specs/auth/plan.md
- Related ADRs: none
- Evaluator Evidence: history/prompts/auth/1-auth-spec-created.spec.prompt.md