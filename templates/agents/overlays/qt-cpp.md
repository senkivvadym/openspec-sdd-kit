## Domain Guardrails (Qt C++ Desktop)
- **UI-thread affinity:** All `QWidget` / QML UI state mutations must run on the main GUI thread. Never touch UI objects directly from worker threads; cross threads via queued signals/slots or explicit thread-safe handoffs.
- **No blocking I/O on the GUI thread:** Serial/USB/network/filesystem operations that can stall must run asynchronously or on a dedicated worker thread.
- **Explicit `QObject` ownership:** Use parent-child `QObject` trees or RAII smart pointers (`std::unique_ptr`) cleanly — never mix raw `delete` with `QObject` parent ownership (`deleteLater()` for cross-thread teardown).
- **Core logic decoupled from UI:** Keep protocol/device/model logic in Qt-light or pure C++ libraries testable headless via CTest / Qt Test without requiring a live display.
- **Compiler hygiene:** Build cleanly with warnings-as-errors (`-Wall -Wextra -Werror` / `/W4 /WX`).

## Verification Harness (Example: CMake + Ninja + CTest)
- **Configure & Build:** `cmake --preset desktop-debug && cmake --build --preset desktop-debug`
- **Headless Test (Linux/CI/agent terminals):** `QT_QPA_PLATFORM=offscreen ctest --preset desktop-debug --output-on-failure`
- **Headless Test (Windows PowerShell):** `$env:QT_QPA_PLATFORM="offscreen"; ctest --preset desktop-debug --output-on-failure`
- **Spec gate:** `openspec validate --all --strict --json`
