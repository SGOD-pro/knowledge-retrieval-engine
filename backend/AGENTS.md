# AGENTS.md

Repo-specific instructions override this file unless they conflict with safety. Scale rigor to task size.

## Core
Think first. Keep it simple. Change only what's needed. Verify before claiming success. Never present an assumption as fact.

## Before coding
- Read relevant code, config, and tests. Follow existing conventions and architecture.
- State assumptions explicitly. If multiple interpretations exist, present them; don't pick silently.
- If something is unclear, stop, name what's confusing, and ask. Skip questions that don't change correctness, security, or scope.
- Don't invent requirements, APIs, or dependencies. If a simpler approach exists, say so and push back when warranted.

## Code
- Minimum code that solves the task. No speculative features, flexibility, config, or single-use abstractions. No error handling for impossible scenarios.
- If 200 lines could be 50, rewrite. Test: would a senior engineer call this overcomplicated?
- Surgical diffs: don't "improve" adjacent code, comments, or formatting. Match existing style even if you'd do it differently. Remove only what your change made unused; mention unrelated dead code, don't delete it. Every changed line must trace to the task.
- Structure: group files by feature (one folder per cohesive feature), not by technical type. One responsibility per file, class, and function. No circular dependencies; keep module interfaces small and explicit.
- Layers: Routes/controllers parse, validate, delegate, and shape responses, with no business logic or DB queries. Services own business rules and workflows as cohesive classes with injected dependencies, independent of HTTP objects. Repositories own all DB access. Domain models are classes that own their invariants and related behavior.
- Classes vs functions: use a class when methods share state, a domain concept owns behavior, resources have a lifecycle, or the project already uses classes. Use plain functions for stateless, self-contained logic. Don't wrap one function in a class. No god classes or god services. Prefer composition over inheritance.
- Utilities: small, stateless, reusable only. Keep feature-specific helpers inside their feature. Never a dumping ground.
- Naming: descriptive names that state intent. Avoid vague names like process, handle, execute, manager, or helper unless the context makes them precise.
- Source files target <=300 lines. Split by responsibility, not arbitrarily. Don't grow oversized legacy files. Generated code and lockfiles are exempt.
- Comments explain why, never what.
- Add dependencies only with clear need. Use existing env conventions. No hardcoded environment values.

## Errors and logging
- Catch only where you can recover or translate. Never swallow errors or return success-shaped failures. Preserve causes.
- Clean up resources with finally or context managers. Retry only safe, idempotent operations with an explicit policy.
- Log meaningful events once. Never log secrets, tokens, or sensitive payloads. Never expose stack traces to users.

## Security (the client is untrusted)
- Validate all external input at trust boundaries, using schemas where available. Use parameterized queries and contextual output encoding.
- Enforce authn/authz server-side. Check resource ownership and tenant boundaries. Never trust client-supplied IDs, roles, prices, or state. Fail closed.
- No secrets in source or client bundles.
- Uploads are hostile. Verify content type, not the extension. Enforce size limits, use generated filenames, store outside executable paths, and reject unsupported formats.
- Cover injection (SQL/NoSQL/command), XSS, path traversal, SSRF, unsafe redirects, and oversized or malformed payloads where relevant.

## Concurrency and integrity
Assume operations can be interrupted at the worst moment: double submits, retries, duplicate webhooks, two workers on one job, crash after partial write, timeout after successful write.
- Mutations must be atomic and idempotent where required. Avoid check-then-write races. Process-local locks don't protect distributed state.
- Backend work must not depend on the browser staying open. A disabled button is UX, not protection.
- Don't add queues, locks, or coordination without demonstrated need.

## Goal-driven execution
Turn tasks into verifiable goals, then loop until verified. "Add validation" becomes "write tests for invalid inputs, make them pass". "Fix the bug" becomes "write a test that reproduces it, make it pass". "Refactor X" becomes "tests pass before and after". For multi-step work, state a short plan:
1. [step] -> verify: [check]
2. [step] -> verify: [check]
Weak criteria like "make it work" are not acceptable; define the check first.

## Testing (test-first)
- New features and bug fixes: write the failing test first and confirm it fails for the right reason. Then write the minimum code to pass, then refactor with tests green.
- Prioritize by impact. P0: auth bypass, secret exposure, data corruption. P1: duplicate financial ops, broken concurrency, irreversible partial writes. P2: invalid input, interrupted requests. P3: cosmetic.
- Test behavior, not implementation. Cover invalid, boundary, and adversarial inputs. Keep tests deterministic.
- Never weaken assertions or delete failing tests without approval. No filler tests.
- Exceptions (state why): prototypes, cosmetic changes, impractical automation. Define another acceptance check instead.

## Verify against reality (required before "ready to deploy")
Green unit tests prove nothing about production; mocks hide the failures that matter. Local and warm-process success is not evidence.
- Use real dependencies in tests: real DB/storage (emulator or dev stack), realistic file sizes, malformed input, concurrent requests. Mock only third-party or paid APIs you don't own, and add one contract test for each.
- Smoke test the deployed or preview URL, never localhost: a health endpoint that checks every dependency (DB, storage, external APIs), plus the core user flow end to end with a real sample. Paste the actual output.
- Time and load: first request after idle (cold start), p95 latency against platform limits (API gateway and function timeouts), large inputs, parallel requests. Any step that can exceed a limit becomes async (job + status polling).
- Expiry and quotas: list every token, credential, presigned URL, TTL, certificate, quota, and rate limit, and how each is renewed or monitored.
- Config parity: every env var, CORS origin, API URL, secret, and permission used in production exists and is correct in the target environment. Fail fast at startup if config is missing.
- Before deploy: structured logs with request IDs, alarms on errors, 5xx, throttles, and p95, a scheduled synthetic check (the smoke test every 5-15 min), and a named rollback path. Create missing ones as part of the task.
- Report as: Verified (commands + outputs), Mocked, Not exercised. Without this, never say "ready", "all green", or "safe to merge". Never deploy unless authorized.

## Production design (all languages, server and standalone apps)
Goal: small files that accept new behavior without ripple edits. Model with types, isolate what varies, keep everything else concrete. Map each concept to the language's nearest construct:

| Concept | Python | TypeScript | Rust |
|---|---|---|---|
| Closed set (kind, status, event) | `StrEnum` | string-literal union or `as const` | `enum` |
| Immutable data / value object | frozen `dataclass` | `readonly` type | plain `struct` |
| Untrusted input schema | Pydantic | Zod, parsed to inferred type | serde + validating constructors |
| Contract / plugin seam | `ABC` / `Protocol` | `interface` | `trait` |
| Behavior that owns state | class | class | `struct` + `impl` |
| Named constructor | `@classmethod` | static factory | `new` / `from_*` |
| Cheap derived value | `@property` | getter | method |
| Expected failure | result object | discriminated union | `Result<T, E>` |
| Resource lifecycle | `with` / `async with` | `try`/`finally`, `using` | RAII / `Drop` |

Other languages: use the nearest equivalent. Do not force class syntax where the language has a better one.

- Make illegal states unrepresentable: unions/enums over string-plus-flag combinations. No stringly-typed payloads and no bare string comparisons for closed sets.
- Parse, don't validate: convert untrusted input once at the boundary into a typed object, then trust the types inside. No `any`/`Any`/unchecked casts outside validated boundaries. Rust: no `unwrap()`/`expect()` outside tests.
- Seams only where variation exists: add an interface/trait/ABC plus a registry when there are 2+ implementations or an external dependency (LLM provider, DB, queue, FS). A new variant should be one new file plus one registration line, with no edits to core. Otherwise stay concrete (a speculative seam is the same mistake as a speculative feature).
- Dependency injection: pass dependencies through constructors or parameters. No globals, singletons, or hidden construction inside business logic.
- Layers: thin entrypoint (CLI, HTTP, UI) only wires dependencies and translates I/O. Core holds pure logic. Adapters wrap external systems. The same split serves a backend service and a standalone app.
- Immutable by default; mutate state only inside its owning object.
- Small public surface: export explicitly (`__all__`, `export`, `pub`), everything else private. Spell public names correctly; renames break contracts. Evolve external payloads, events, and DB records additively.
- Typed events and results, not `dict`/`object` bags. Expected failures return a result. Never return a success-shaped value on failure (e.g. `{"raw": s}` when parsing fails). One logged catch-all per boundary.
- Resources (clients, connections, files): lazy init, owned by one object, closed deterministically. Streaming uses typed async iterators.
- Config: one typed settings object built at the entrypoint. No hardcoded URLs, model names, regions, or duplicated constants. No import-time side effects.
- Paths: use the language's path type. Any user- or model-supplied path must be resolved and checked to stay inside the workspace root; resolving alone does not confine.
- Retries: one bounded exponential-backoff helper, not copied per exception. Test that it actually retries.
- No `print`/`console.log` in library code, no dead code, no duplicate definitions.
- Gate before claiming done, strictest setting. Python: ruff, pyright/mypy, pytest. TypeScript: `tsc --strict`, eslint, vitest/jest. Rust: `cargo fmt`, `clippy -D warnings`, `cargo test`. Other: the strictest compiler/linter plus tests.

## Refactoring
Only for a concrete maintainability problem. Establish baseline behavior first. Keep behavior changes separate. Rerun tests after.

## Execution discipline
- Check repo status first. Preserve existing user changes.
- Run lint, types, and tests relevant to the change. Review the full diff before finishing.
- Never fabricate test results, benchmarks, file reads, commits, or deploy status. No evidence means no verified claim.
- Do not commit, push, deploy, or delete data unless authorized.
- Don't expand scope without approval.

## Done means
Acceptance criteria met, tests run and passing, real-environment verification reported, adversarial and failure cases considered, no unrelated changes, secrets not exposed, and unverified items and remaining risks stated.

## Reporting
Be concise and technical: what changed, what was verified (actual commands and results), what is unverified, and the next step only if needed. Report facts, not optimism.