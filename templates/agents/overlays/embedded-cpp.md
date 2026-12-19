## Domain Guardrails (Bare-Metal / Multi-MCU Embedded C/C++)
- **Zero dynamic allocation in runtime path:** No `new`, `delete`, `malloc`, `free`, or heap-allocating STL containers (`std::vector`, `std::string`, etc.) in firmware core code (`include/`, `src/`).
- **No exceptions / no RTTI (where configured):** Core libraries must compile cleanly with `-fno-exceptions -fno-rtti` and `-Wall -Wextra -Wpedantic -Werror`.
- **ISR & concurrency safety:** Interrupt handlers must be lock-free, O(1), non-blocking, and allocation-free; document shared-state synchronization (atomics, critical sections, SPSC rings) explicitly.
- **HAL-decoupled core:** Keep protocol codecs, state machines, and control algorithms pure C/C++ operating on `std::span` / byte streams / thin hardware interfaces so they run identically on host (MSYS2 GCC / Linux GCC / MSVC) and target MCUs (ARM GCC).
- **Bounded & deterministic:** Use fixed compile-time buffers; document RAM/flash/per-byte complexity impact on changes.
- **Multi-target awareness:** When modifying shared cross-MCU IPC/wire contracts, update both sides and the shared capability spec in the same change.
- **Hardware-only scenarios:** Tag silicon/DMA/peripheral timing checks explicitly as `[HIL]` or `[manual]` in specs/tasks instead of writing fake mocks.

## Toolchain & Verification Harness (Example: CMake + Ninja + CTest)
- **Shell / Toolchain Env:** `<e.g., MSYS2 UCRT64 (C:\msys64\ucrt64\bin), MSVC vcvars64.bat, or arm-none-eabi-gcc on PATH>`
- **Host unit tests:**
  - `cmake --preset host-debug && cmake --build --preset host-debug`
  - `ctest --preset host-debug --output-on-failure`
- **Target firmware builds (adjust per MCU/processor in this device):**
  - Main MCU: `cmake --build --preset target-mcu-main` (`arm-none-eabi-size <elf>`)
  - Co-processor / Bootloader (if present): `cmake --build --preset target-coproc`
- **Spec gate:** `openspec validate --all --strict --json`
