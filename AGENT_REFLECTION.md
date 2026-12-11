# Reflection – TodoPro API

## 1. Time Tracking

Total estimated active development time with AI assistance: **4.5 hours**.

The time below is reconstructed retrospectively from my work history and conversation timestamps. It is not exact stopwatch data.

| Date | Estimated time | AI usage |
|---|---:|---|
| 8 December 2026 | 1 hour | Project setup, environment configuration and implementation guidance |
| 9 December 2026 | 1.5 hours | API development, authentication, CRUD functionality and debugging |
| 10 December 2026 | 2 hours | Testing, coverage verification, Docker deployment, documentation and GitHub |
| **Total** | **4.5 hours** | |

### Estimated time by development phase

| Phase | Estimated AI-assisted time | How AI was used |
|---|---:|---|
| Project setup and environment | 0.5 hours | Project structure, dependencies and uv configuration |
| Database models and schemas | 0.5 hours | SQLAlchemy models and Pydantic schemas |
| Authentication | 0.5 hours | Password hashing, JWT creation and verification |
| TODO CRUD endpoints | 0.75 hours | Endpoint implementation, ownership checks and debugging |
| Automated testing and coverage | 0.75 hours | Test-case generation, debugging and coverage analysis |
| Docker setup and deployment | 0.5 hours | Dockerfile creation, image builds and container troubleshooting |
| README and documentation | 1 hour | README, CLAUDE.md, reflection, Git and submission evidence |
| **Total** | **4.5 hours** | |

*Phase allocations are retrospective estimates. They are not separately recorded stopwatch durations.*

## 2. What AI Was Great At

- Breaking a large assignment into smaller, manageable development tasks.
- Generating initial FastAPI code, SQLAlchemy models, Pydantic schemas and API routes.
- Explaining concepts such as JWT authentication, password hashing, ASGI servers, Docker and dependency injection.
- Helping create automated tests for authentication, CRUD operations, validation and user-specific access.
- Reviewing code and explaining errors.
- Creating a multi-stage Dockerfile and guiding container deployment.

## 3. What AI Struggled With

- Some instructions initially assumed I was running commands from the project directory when I was actually in its parent directory.
- Environment-specific issues, such as missing PATH entries for uv and Docker credential helpers, required additional troubleshooting.
- Some guidance needed to be checked against actual terminal output.
- The initial implementation used `/auth/register` and `/auth/login`, while the assignment specified `/signup` and `/login`. This mismatch was subsequently corrected by exposing `/signup` and `/login` as canonical routes while retaining the earlier routes as backward-compatible aliases.

## 4. Things I Had to Manually Fix or Verify

- Corrected terminal navigation and environment configuration.
- Fixed PATH issues for uv and Docker.
- Corrected the `.gitignore` pattern so generated `.egg-info` files would not be committed.
- Verified that `.env`, `.venv` and local database files were excluded from Git.
- Troubleshot Docker's credential-helper configuration.
- Ran the test suite and checked the coverage report.
- Built and ran the Docker container.
- Tested the API through Swagger UI and curl.
- Verified that TODO data persisted after restarting the container.
- Added tests for unknown-email login and retrieval of a nonexistent TODO after reviewer feedback.
- Saved test, coverage, Docker build and runtime verification evidence.

## 5. My Speed vs. Estimate

- Estimated time without AI: **12 hours**.
- Estimated time with AI: **4.5 hours**.
- Estimated speedup: **2.67x**.

Calculation:

`12 / 4.5 = 2.67x`

The 12-hour solo estimate is my retrospective estimate of the time needed without AI assistance, not a measured benchmark.

AI reduced the time required to research documentation, write boilerplate code and troubleshoot unfamiliar concepts. However, I still needed to understand the implementation, execute commands, inspect errors and verify results.

## 6. What I Would Do Differently Next Time

- Track time separately for each development phase from the beginning.
- Convert assignment requirements into a checklist before writing code.
- Ask AI to map every required endpoint against the assignment before implementation.
- Work in smaller steps and test each component before moving forward.
- Ask AI to explain important code blocks so I can confidently discuss them in an interview.
- Run the complete test suite and Docker build before considering the project finished.
- Save important terminal outputs and validation results as evidence.
- Review the final GitHub repository against the assignment checklist before submission.

## 7. Key Learning

This project taught me that AI can accelerate software development, but it does not replace understanding, testing or verification.

I learned how authentication, database operations, API endpoints, automated testing and Docker deployment fit together in a working application.

More importantly, I gained experience troubleshooting environment issues and validating an application independently.

My biggest takeaway is that using AI effectively requires asking precise questions, understanding the generated code and verifying every important result.

## 8. Authentication Technology Choices

The assignment specified Passlib with bcrypt for password hashing and python-jose for JWT handling. I chose alternative libraries intentionally:

- **Password hashing — pwdlib with Argon2:** I selected Argon2 because it is a modern, memory-hard password hashing algorithm. I used `PasswordHash.recommended()` to apply a recommended hashing configuration rather than implementing password hashing manually.
- **JWT handling — PyJWT:** I selected PyJWT for token creation and verification. The implementation uses HS256 signing, a 30-minute token expiration, and the user's ID in the token's `sub` claim.

These choices preserve the required authentication behaviour while using a different implementation stack.

## 9. Preventing User Enumeration

The login endpoint returns the same HTTP 401 response and generic message — `Invalid email or password` — for both an unknown email address and an incorrect password.

This avoids revealing whether an account exists through differences in the API response.

The authentication test suite includes separate tests for incorrect passwords and unknown email addresses to verify this behaviour.

The protected TODO endpoints also return a generic 401 response when authentication is missing, invalid or expired. A user whose ID in the token does not correspond to an existing account is also rejected.

## 10. Backward-Compatible Authentication Routes

The API exposes `/signup` and `/login` as the canonical authentication endpoints specified in the assignment. I retained `/auth/register` and `/auth/login` as backward-compatible aliases so that existing clients and tests using the earlier route structure continue to work.

## 11. Python Version

The assignment specified Python 3.12. I chose Python 3.13.18 to develop and validate the application using a newer Python runtime.

The project was developed and tested using Python 3.13.18, including the automated test suite and Docker deployment.

I acknowledge that I did not separately validate compatibility with Python 3.12. The Dockerfile also uses Python 3.13 to maintain consistency between the development and deployment environments.

## 12. Agent Build: TODO Tags

The follow-on agentic build extended the existing FastAPI TODO API with a reusable, user-owned tagging system. The feature specification is documented in `spec_tags.md`.

The feature includes:
- Creating, listing, updating and deleting user-owned tags.
- Assigning and removing tags from TODOs.
- Preventing users from accessing another user's tags or TODOs.
- Filtering TODOs by multiple tags using AND semantics.
- Preventing duplicate tag names for the same user through normalized names.
- Database relationships and migration support.

The implementation was primarily developed with Codex. I used the agent to plan and implement the feature, while independently reviewing its output and validating the important behaviours.

### What went well
- Codex handled much of the initial implementation, including SQLAlchemy relationships, API routes, schemas and tests.
- The existing authentication and ownership model provided a useful foundation.
- The agent helped establish Alembic migration infrastructure.
- Iterative review allowed the implementation to improve without requiring me to write every component manually.

### What needed review and correction
- SQLite foreign-key enforcement was initially missing. I identified the issue and had Codex add explicit SQLite foreign-key enforcement.
- Alembic log messages appeared twice. This was corrected through a small logging configuration change.
- The initial tests did not cover several important security and error-handling cases.
- I independently reviewed the migration implementation and tested both populated and empty database downgrade scenarios.

### Verification
The final verified test results for this build were:

- **41 automated tests passed.**
- **99% overall statement coverage.**
- SQLite migration upgrade and empty-database downgrade passed.
- Downgrade of a populated database was correctly refused.
- Existing application data and migration version were preserved after the refused downgrade.
- Database session cleanup was tested under normal and exceptional execution.

PostgreSQL SQL generation was tested, but a live PostgreSQL migration was not independently verified.

## 13. Agentic Development Reflection

### What the agent did well
- Converted the feature specification into an implementation plan.
- Generated the initial feature implementation and supporting tests.
- Handled repetitive API and database code efficiently.
- Implemented requested corrections during iterative development.
- Helped establish migration infrastructure and documentation.

### What the agent did poorly
- The initial implementation missed SQLite foreign-key enforcement.
- Some important security and error-handling paths were not covered initially.
- The duplicate Alembic logging configuration required investigation.
- Agent-reported test results and implementation claims still needed independent verification.

### What I had to take responsibility for
- Reviewing data relationships and authorization boundaries.
- Identifying missing database-level protections.
- Testing migrations against separate temporary databases.
- Verifying that populated databases were protected from destructive downgrades.
- Reviewing actual test files rather than relying only on the agent's summaries.
- Deciding which uncovered branches warranted additional tests.

### What I learned

This build demonstrated that agentic development is more than asking an AI to generate code. A good specification helps the agent work independently, but the developer remains responsible for reviewing architectural decisions, checking security boundaries, reproducing issues and validating results.

I found that Codex was particularly useful for scaffolding, repetitive implementation and test generation. Human review was especially important for database integrity, authorization, migration safety and subtle edge cases.

My biggest takeaway is that **effective agentic development requires a balance between delegation and independent verification.** The goal is not to accept generated code quickly, but to use the agent to accelerate development while retaining responsibility for the quality of the final application.

### Would I use an agent again?

Yes. I would use an agent again for a substantial feature, particularly when working with an existing codebase. However, I would define acceptance criteria more precisely, request focused changes, inspect diffs after each iteration and run independent verification before considering the work complete.

### Tips for future agentic builds
- Start with a detailed specification and explicit acceptance criteria.
- Ask the agent to inspect the existing architecture before changing it.
- Implement and verify features in small increments.
- Include negative and security-related tests from the beginning.
- Test migrations against both fresh and populated databases.
- Review actual source files and Git diffs.
- Track time separately for specification, implementation, review and polishing.
- Never treat an agent's statement that something works as a substitute for independent verification.