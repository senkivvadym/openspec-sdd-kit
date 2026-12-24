## Domain Guardrails (General Software — Python / TypeScript / Go / Backend)
- **Strict typing & lint hygiene:** Keep static type checks and linters green with zero warnings; never silence errors with broad ignores without an inline rationale.
- **Boundary validation:** Validate external inputs (HTTP, CLI, files, queues) at system boundaries and fail fast with explicit, typed errors.
- **Pure core, thin edges:** Keep business rules decoupled from network, filesystem, and database I/O so unit tests run deterministically in milliseconds.
- **No silent side effects:** Avoid hidden global state, unclosed handles, or unlogged fallback behavior on failure paths.

## Toolchain & Verification Harness (Replace With Project Commands)
- **Lint / Typecheck:** `<e.g., ruff check . && mypy src/  |  npm run lint && npm run typecheck  |  go vet ./...>`
- **Unit / Integration Tests:** `<e.g., pytest -q  |  npm test  |  go test ./...>`
- **Spec gate:** `openspec validate --all --strict --json`
