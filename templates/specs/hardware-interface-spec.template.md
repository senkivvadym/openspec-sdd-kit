# Hardware / Peripheral Interface Spec: [Peripheral / Protocol Name]

- **Status:** Draft | Clarified | Approved | Archived
- **Target MCU / Board(s):** [e.g., STM32F407 / Host Mock]
- **Owner:** [Human Name]
- **Last Updated:** YYYY-MM-DD

> Use alongside `openspec/changes/<change>/design.md` and `specs/<capability>/spec.md` for bare-metal/RTOS peripherals, DMA pipelines, and wire protocols.

---

## 1. Purpose & Hardware Boundary
<!-- What physical peripheral, bus (SPI/I2C/UART/CAN/DMA), or wire protocol does this own? -->

## 2. Electrical, Pinout & Resource Budgets
- **Bus / Peripheral Instance:** [e.g., SPI2, DMA1 Stream 3/4, 8 MHz, Mode 0]
- **RAM / Flash Budget:** [e.g., Static RAM <= 512 B, zero dynamic allocation]
- **Timing / Latency Budget:** [e.g., ISR runtime <= 15 us; poll timeout <= 50 ms]

## 3. Concurrency & ISR Contract
- **ISR Context:** [Which callbacks/handlers run in ISR; allowed O(1) lock-free operations]
- **Task / Thread Context:** [Which APIs are callable from RTOS tasks / main loop; synchronization primitive]

## 4. Failure Modes & Recovery
- **Bus Timeout / NACK / CRC Error:** [Exact retry count, fault counter, safe fallback state]
- **Brown-Out / Watchdog / Reset State:** [Safe pin & state-machine initialization]

## 5. Verification Split (Host vs. Target vs. HIL)
- [ ] **AC1 (Host):** Pure protocol/state-machine logic verified on host via automated tests with mock HAL.
- [ ] **AC2 (Target):** Target firmware builds cleanly with warnings-as-errors and within RAM/Flash budgets (`arm-none-eabi-size`).
- [ ] **AC3 (`[HIL]` / `[manual]`):** Hardware-in-the-loop or bench smoke check documented with probe/bus capture.
