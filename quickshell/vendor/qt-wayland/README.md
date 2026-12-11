# Qt Wayland NO_KEYMAP descriptor

Fedora's `qt6-qtbase-gui-6.11.2-4.fc45.x86_64` leaks the file descriptor from
`wl_keyboard.keymap` events with format `NO_KEYMAP`. The Fedora build is checked
by its library checksum before the Quickshell service loads the workaround.
Other Qt builds use the normal launcher path.

[Qt upstream commit d0625bc4](https://github.com/qt/qtbase/commit/d0625bc4ce99bfd07700664269d90a114dfa096a)
closes the descriptor on every path. The local workaround delegates the original
callback and closes the descriptor only on the path that leaks in the checked
build. Remove the workaround when the Fedora Qt in use ships the upstream fix.

Build for the running user with `bash scripts/build-quickshell-keymap-fix.sh`.
The artifact is loaded on the next start of `quickshell.service`.
