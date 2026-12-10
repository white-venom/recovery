Read `README.md`, `HANDOFF_Edrive_Recovery.md`, and `HANGING_HDDS_DDRESCUE_GUIDE.md` first.

Confirm with me that HDD #1 (`E:` desktop drive) is already completely recovered and backed up before touching HDD #2 or HDD #3.

Then help me recover the two hanging laptop HDDs one at a time in Linux (Kali or Parrot OS) using read-only diagnostics and `ddrescue`:
1. Check current environment, connected healthy storage, and free space on the destination drive first (`lsblk`, `df -h`). Do NOT guess any `/dev/sdX` path.
2. Guide me step by step to connect **one** failing HDD at a time while watching `sudo dmesg -w` to see whether it is a bad-sector timeout issue or a hardware/controller lockup.
3. Never run `fsck`, `chkdsk`, `ntfsfix`, format, or read-write mount commands on the failing HDD.
4. Always use `ddrescue` with `-n` first and a persistent `.map` file on a healthy destination drive, then extract files read-only from the `.img` clone (not the physical drive).
5. Any sorting or cleanup of extracted files must use moves only — no delete step of any kind.
6. Keep replies short, direct, and ask every question to me as a `# **bold large heading?**` with a short `Current status:` line.
