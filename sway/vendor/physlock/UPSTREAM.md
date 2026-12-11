# physlock for the Sway TTY lock

Source: https://github.com/muennich/physlock
Commit: `4fbacee834abef613d7f4bd37d52a9f5fe269c82`
License: GPL-2.0-or-later; original notices and LICENSE are retained.

Local changes:

- Use the dedicated `sway-tty-lock` PAM service and the active session's user.
- Keep PAM's `misc_conv` password reader, with exactly `Password: ` as its prompt.
- Keep messages in English and retry authentication errors without switching to root.
- Require the virtual-console switch lock to succeed.
- Report systemd readiness only after the protected console and password prompt exist.
- Update logind's LockedHint on lock and successful unlock.
- Use Linux-console DPMS, with 30-minute mains / 5-minute battery blanking.
- `-b` blanks immediately; the first key wakes the console and is discarded.
- SIGUSR1 wakes the display after resume, without authenticating or unlocking.
- Finish console writes and restore the previous blanking timeout before
  returning the display to Sway. Update LockedHint after the VT switch.
- Close TTY descriptors before switching and retry a transient busy TTY during
  deallocation.

The installed executable is root-owned mode 0755, without setuid. A root-owned
wrapper exposes only `lock`, `idle`, `wake`, and `suspend` through four exact
sudoers rules. The suspend action waits for the console lock to be ready and
releases its startup mutex before calling systemctl, allowing swayidle's
before-sleep callback to run without a deadlock.
The password is read on the real TTY by PAM; it is never passed through scripts,
command arguments, files, the Wayland clipboard, or logs.
