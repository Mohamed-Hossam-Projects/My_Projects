# Operating System Utilities

C utilities demonstrating Linux user-management, group-management, account-management, and scheduling concepts.

## Files

- `RR.py`: round-robin scheduling implementation
- `RR1.py`: alternate round-robin scheduling implementation
- `user_group_manager_cli.c`: menu-driven command-line user and group manager
- `user_group_manager_cli_hidden_password.c`: command-line variant that hides password input
- `user_group_manager_gui.c`: GTK graphical user and group manager
- `user_group_manager_cli.1`: Unix manual-page source for the CLI manager

## Requirements

- Linux or a Linux-compatible environment
- GCC
- GTK 3 development libraries for the GUI manager
- `sudo` access for account-management operations

Install GTK dependencies on Debian/Ubuntu:

```bash
sudo apt update
sudo apt install build-essential libgtk-3-dev
```

## Build and Run

Command-line utility:

```bash
gcc user_group_manager_cli.c -o user_group_manager_cli
./user_group_manager_cli
```

GTK utility:

```bash
gcc user_group_manager_gui.c -o user_group_manager_gui $(pkg-config --cflags --libs gtk+-3.0)
./user_group_manager_gui
```

Round-robin examples:

```bash
python3 RR.py
python3 RR1.py
```

The hidden-password CLI variant can be built with `gcc user_group_manager_cli_hidden_password.c -o user_group_manager_cli_hidden_password`.

View the CLI manual with `man ./user_group_manager_cli.1`.

## Safety

The account-management programs execute privileged Linux commands. Run them only in a disposable environment or VM and review the source before granting elevated access.
