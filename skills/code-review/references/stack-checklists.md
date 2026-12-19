# Stack-Specific Code Review Checklists

Load only the section matching the target repository's stack. Always defer to the target repository's `AGENTS.md` if rules conflict.

## Bare-Metal / Multi-MCU Embedded C/C++
- **Zero heap allocation:** Check diff for `new`, `delete`, `malloc`, `calloc`, `realloc`, `free`, `std::vector`, `std::string`, `std::function`, `std::shared_ptr`, or dynamic formatting in library/runtime paths.
- **No exceptions / no RTTI:** Confirm no `throw`, `try`, `catch`, `dynamic_cast`, or `typeid` in code built with `-fno-exceptions -fno-rtti`.
- **ISR & concurrency bounds:** Verify ISR-callable paths are O(1), lock-free, non-blocking, and avoid unbounded loops or blocking HAL/logging calls. Audit `volatile` vs. `std::atomic` / memory ordering carefully.
- **Integer hygiene & endianness:** Watch for implicit `int` promotion narrowing under `-Wconversion`, signed/unsigned comparisons, shift UB, and unaligned/host-endianness-dependent struct casts over wire buffers.
- **Stale buffer / state leaks:** Verify parsers/decoders clear valid-length markers on checksum/length errors and mid-frame `reset()`.
- **Multi-MCU contracts:** Confirm wire/IPC changes updated both producer and consumer targets consistently.

## Qt C++ Desktop
- **UI-thread affinity:** Verify no `QWidget` or QML UI state is mutated from worker threads; cross-thread updates must use queued signals/slots or explicit thread-safe handoffs.
- **No GUI-thread stalls:** Check for synchronous serial/USB/socket/disk waits (`waitForReadyRead`, blocking `QEventLoop`, heavy loops) on the GUI thread.
- **`QObject` lifetime & ownership:** Ensure parent-owned `QObject`s are not also managed by `std::unique_ptr` or raw `delete`; cross-thread deletion must use `deleteLater()`.
- **Signal/slot hygiene:** Check for dangling receiver captures in lambdas (missing context `QObject` argument to `connect`) and duplicate connections in re-entrant init paths.

## Rust
- **No hidden panics in library paths:** Flag `.unwrap()`, `.expect()`, unchecked slice indexing (`buf[i]`), or unchecked arithmetic in non-test library code.
- **`unsafe` justification:** Every `unsafe` block must carry an adjacent `// SAFETY:` comment proving all preconditions, aliasing, and lifetime invariants.
- **`#![no_std]` integrity:** Confirm `no_std` crates/modules do not pull accidental `std` or `alloc` dependencies outside gated features.
- **Error & Drop paths:** Verify partial failures leave state machines consistent and do not leak FFI/hardware handles.
