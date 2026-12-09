# Recovery Workspace (Desktop Continuation)

Open this folder in Antigravity on the desktop and start by inspecting the **real** machine state directly.

## Current Status (10 Dec 2026)

- **Desktop boot (`grub rescue`):** Solved.
- **USB test on laptop:** Did not enumerate on USB-SATA adapter; continuing directly on desktop.
- **Scope:** 3 HDDs total — **never mix them**:
  1. **HDD #1 (Desktop `D:` / `E:`):** Recover remaining ~17,000 photos + ~62 GB video (see `HANDOFF_Edrive_Recovery.md` for background; verify actual current state on desktop first).
  2. **HDD #2 & #3 (Two laptop HDDs that hang PC):** Handle **after** HDD #1 is recovered and backed up. Test via Linux/Kali (`dmesg`, `ddrescue` with bad-sector skip/timeouts) — do not let Windows freeze-retry them.

## Hard Rules (Non-Negotiable)

- **ZERO** delete, format, `chkdsk`, or disk "repair" on data partitions (`E:` or the 2 hanging HDDs).
- Sorting/cleanup scripts must use **moves only** — no delete step of any kind.
- Never write recovery output to `E:`.
- Watch desktop `C:` free space (was ~7 GB) before installing tools or writing temp files.

## First Step on Desktop

Run the read-only inspection script first so Antigravity sees the exact current disk, space, and recovery state:

```powershell
powershell -ExecutionPolicy Bypass -File .\tools\inspect_desktop.ps1
```

Then ask Antigravity to inspect `D:\New folder (3)` (if present) using `.\tools\inventory_recovered.py` and continue recovery from real desktop state.
