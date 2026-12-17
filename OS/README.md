# Operating System Utilities

C utilities demonstrating Linux user-management, group-management, account-management, and scheduling concepts.

## Files

- `task.c`: menu-driven command-line user-management utility
- `task1.c`: GTK graphical user and group manager
- `task2.c`: additional C exercise
- `RR.py`: round-robin scheduling implementation
- `RR1.py`: alternate round-robin scheduling implementation
- `usermgr.1`: Unix manual-page source

## Requirements

- Linux or a Linux-compatible environment
- GCC
- GTK 3 development libraries for `task1.c`
- `sudo` access for account-management operations

Install GTK dependencies on Debian/Ubuntu:

```bash
sudo apt update
sudo apt install build-essential libgtk-3-dev
```

## Build and Run

Command-line utility:

```bash
gcc task.c -o task
./task
```

GTK utility:

```bash
gcc task1.c -o task1 $(pkg-config --cflags --libs gtk+-3.0)
./task1
```

Round-robin examples:

```bash
python3 RR.py
python3 RR1.py
```

## Safety

The account-management programs execute privileged Linux commands. Run them only in a disposable environment or VM and review the source before granting elevated access.
