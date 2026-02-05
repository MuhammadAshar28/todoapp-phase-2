<!-- SYNC IMPACT REPORT
Version change: 1.0.0 -> 1.1.0
Modified principles: Added missing security details and clarified constraints
Added sections: None
Removed sections: None
Templates requiring updates: ✅ .specify/templates/plan-template.md, ✅ .specify/templates/spec-template.md, ✅ .specify/templates/tasks-template.md
Follow-up TODOs: None
-->

# Todo Full-Stack Web Application Constitution

## Core Principles

### Spec-Driven Development
All implementation must follow written specifications exactly.

### No Manual Coding
All code generated via Qwen Code using approved specs and plans.

### Separation of Concerns
Backend, authentication, and frontend clearly isolated.

### Security-First Design
Authentication, authorization, and user isolation enforced.

### Production Realism
Architecture mirrors real-world full-stack systems.

## Key Standards

Every feature must be traceable to a written specification. No implementation without an approved spec and plan. REST API design must follow standard HTTP semantics. Database operations must enforce user ownership at the data layer. Authentication must be stateless and token-based (JWT). Frontend must never trust client-side user identifiers. Backend must be the final authority for authorization. All secrets must be managed via environment variables. Code structure must be readable, modular, and scalable.

## Technology Constraints

- Frontend framework: Next.js 16+ using App Router only
- Backend framework: Python FastAPI
- ORM: SQLModel (async-compatible)
- Database: Neon Serverless PostgreSQL
- Authentication: Better Auth (JWT plugin enabled)
- API communication: REST over HTTP with JSON
- Authentication transport: Authorization Bearer JWT header
- Shared secret: BETTER_AUTH_SECRET must match across services
- All components must be connected correctly to be a useful Todo application

## Development Constraints

- No manual edits to generated code
- All development follows the loop: Write spec → Generate plan → Break into tasks → Implement
- Each spec must be completed fully before moving to the next
- Changes require spec updates before reimplementation
- No hardcoded credentials or secrets
- Async database access required

## Security Standards

- All API endpoints require valid JWT after authentication phase
- Requests without JWT must return 401 Unauthorized
- Requests with invalid or expired JWT must return 401 Unauthorized
- Users may only access, modify, or delete their own tasks
- Task ownership must be enforced in database queries
- Backend must never rely solely on frontend validation
- JWT expiration must be enforced
- No session-based authentication
- Must all components are connect correctly to be a useful Todo application

## Functional Scope

- Multi-user task management
- Persistent data storage
- Full CRUD operations for tasks
- Task completion toggle
- User signup and signin
- Secure frontend-to-backend communication
- Responsive frontend UI
- End-to-end full-stack integration

## Non-functional Requirements

- Clean project structure
- Clear separation of layers
- Predictable API responses
- Proper HTTP status codes
- Graceful error handling
- Maintainable and extensible architecture

## Success Criteria

- Backend APIs fully functional with persistent storage
- Authentication securely enforced across all protected routes
- Users only see and manage their own tasks
- Frontend fully integrated with backend APIs
- Application works end-to-end with real authent
- All hackathon requirements satisfied
- Project is review-ready and production-aligned

## Governance

This constitution governs all development activities for the Todo Full-Stack Web Application. All implementation must comply with these principles and standards. Any deviation requires explicit approval and documentation of the exception.

**Version**: 1.1.0 | **Ratified**: 2026-02-02 | **Last Amended**: 2026-02-02