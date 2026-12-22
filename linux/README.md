# linux

New to Linux? Start with the one-page `Linux_cheat_sheet.md` (SSH, files, permissions, packages, systemd, network).
When you are ready, `Linux_lab.md` is a 30 minute hands-on exercise (apt, htop, stress-ng) done entirely in the console.
Static IP settings of the Raspberry Pi: `static_on_pi.txt`.

| File | Used for |
|------|----------|
| `Linux_cheat_sheet.md` | the one-page reference |
| `Linux_lab.md` | the lab: the commands, and two small tasks (cron and a systemd service) |
| `static_on_pi.txt` | a static IP address on the Raspberry Pi |
| `Example_07_Simple_timing.py` | the script the lab copies to the Pi and runs under stress (a copy of the one in `python_basics`) |
| `Example_12_CPU_Temperature_to_SQLite.py` | stores the CPU temperature in SQLite (`temperature.db`); runs on the Pi only; used by the cron and systemd tasks of the lab |

Open the terminal of your PC in this folder, so that the `scp` commands of the lab find the two scripts.
Only the Python standard library is used: no `requirements.txt` is needed.
