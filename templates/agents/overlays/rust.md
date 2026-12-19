## Domain Guardrails (Rust)
- **No silent panics in library code:** Avoid `.unwrap()`, `.expect()`, and unchecked slice indexing in non-test library paths; return typed errors (`Result<T, E>`).
- **Explicit `unsafe` discipline:** Every `unsafe` block must carry an adjacent `// SAFETY: ...` comment proving all invariants hold.
- **Static & `#![no_std]` hygiene (if applicable):** Keep `#![no_std]` crates free of implicit heap/OS dependencies; gate `std`-only helpers behind features.
- **Linter cleanliness:** Zero warnings under `clippy -D warnings`.

## Verification Harness
- **Format check:** `cargo fmt --check`
- **Lint (std host crate):** `cargo clippy --all-targets -- -D warnings`
- **Test (std host crate):** `cargo test`
- **Embedded / `#![no_std]` crate with default cross target in `.cargo/config.toml`:** pass explicit host target for host tests, e.g. `cargo test --lib --target x86_64-unknown-linux-gnu` (or `x86_64-pc-windows-gnu` / `-msvc`)
- **Spec gate:** `openspec validate --all --strict --json`
