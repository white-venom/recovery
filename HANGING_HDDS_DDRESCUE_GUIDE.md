# Hanging Laptop HDDs (HDD #2 & HDD #3) — Safe Linux `ddrescue` Guide

> **Prerequisite:** Do **NOT** start this until HDD #1 (`E:`) recovery is completely finished and backed up. Handle **one** hanging HDD at a time.

## 1. Why They Hang Windows (and Hardware vs Bad-Sector Difference)

- Windows synchronously retries unreadable sectors and tries to probe/mount NTFS automatically, freezing Explorer and storage I/O.
- On Linux (Kali on desktop or Parrot OS laptop), you can monitor kernel logs (`dmesg`) and use `gddrescue` (`ddrescue`) to **skip bad sectors** and save all readable sectors into an `.img` file with a `.map` progress log.
- **USB vs Direct SATA:** Cheap USB-SATA adapters often drop offline or hang the USB controller on bad sectors. **Direct internal SATA** in the desktop (AHCI) is much more reliable for `ddrescue`.

## 2. Hard Safety Rules

1. **NEVER** run `fsck`, `chkdsk`, `ntfsfix`, or TestDisk partition repair on the failing HDD.
2. **NEVER** mount partitions from the failing HDD in read-write mode.
3. **ALWAYS** verify the exact target device (`/dev/sdX`) by **model, serial, and size** (`lsblk`) before running any command.
4. **ALWAYS** use a **mapfile** (`hdd2.map`) so you can stop/resume without re-reading already copied sectors.
5. **Destination space:** You need a healthy target drive with free space >= the size of the HDD being imaged.

## 3. Step-by-Step Procedure (Kali / Parrot OS)

### Step 1: Prepare & Watch Kernel Logs

Boot Linux with **only** your healthy OS + destination drive connected. Install tools if missing:

```bash
sudo apt update && sudo apt install -y gddrescue smartmontools
```

Open a terminal to watch kernel storage events live:

```bash
sudo dmesg -w
```

Disable desktop auto-mounting (if using a GUI) or keep file manager closed so nothing auto-mounts the drive.

### Step 2: Connect ONE Failing HDD & Identify Device

Connect **one** HDD (via internal SATA hot-plug if AHCI hot-plug is enabled, or boot with it attached). Check `dmesg` and list disks:

```bash
lsblk -o NAME,SIZE,MODEL,SERIAL,TRAN,FSTYPE
```

### Step 3: Check for Hardware / Firmware Lockup (Red Flags)

**STOP immediately** (do not keep hammering the drive) if:
- The drive clicks repeatedly, beeps, or does not spin up.
- `lsblk` never shows the disk, or the whole OS freezes before Linux even reads the partition table.
- `dmesg -w` floods with `COMRESET failed (errno=-16)`, `hard resetting link`, or `I/O error` on sector `0` with zero progress.

Those indicate PCB/head/firmware failure — software (`ddrescue`) cannot bypass a drive that locks the SATA/USB bus itself.

### Step 4: Lower Block Timeout (Avoid 30s+ Hangs per Bad Sector)

Replace `sdX` with the **confirmed** failing disk:

```bash
echo 5 | sudo tee /sys/block/sdX/device/timeout
```

Optional quick SMART check (skip if it hangs):

```bash
sudo smartctl -a /dev/sdX
```

### Step 5: `ddrescue` Pass 1 — Fast Scrape-Skip (Grab Healthy Data First)

Write the image and mapfile to a **healthy** destination drive (e.g. `/mnt/healthy/hdd2/`):

```bash
sudo ddrescue -f -n /dev/sdX /mnt/healthy/hdd2/hdd2.img /mnt/healthy/hdd2/hdd2.map
```

- `-n` (`--no-scrape`): skips unreadable blocks immediately so healthy files are rescued before the drive degrades further.
- You can press `Ctrl+C` anytime and re-run the exact same command; `hdd2.map` resumes where it stopped.

### Step 6: `ddrescue` Pass 2 — Retry & Scrape Remaining Areas (Optional)

Only if Pass 1 finished cleanly and the drive is still responding:

```bash
sudo ddrescue -d -r3 /dev/sdX /mnt/healthy/hdd2/hdd2.img /mnt/healthy/hdd2/hdd2.map
```

*(If using USB-SATA and `-d` fails with direct I/O error, remove `-d`.)*

### Step 7: Recover Files ONLY from the `.img` Copy

Disconnect the physical failing HDD once imaging is complete. Work only on `hdd2.img`:

```bash
sudo losetup -fP --read-only /mnt/healthy/hdd2/hdd2.img
lsblk
# Mount a partition read-only:
sudo mkdir -p /mnt/recover_ro
sudo mount -o ro,noload /dev/loop0p1 /mnt/recover_ro
```

If NTFS/filesystem metadata is damaged inside `hdd2.img`, run `testdisk` / `photorec` / `dmde` against **`hdd2.img`** (never the physical disk), and follow the **moves-only, zero-delete** rule when organizing recovered files.
