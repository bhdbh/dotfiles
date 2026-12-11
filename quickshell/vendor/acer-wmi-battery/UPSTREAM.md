# acer-wmi-battery

Source: https://github.com/frederik-h/acer-wmi-battery

Base commit: `9f90d75cc9237aeed7964622d10dbdf4d2c7b518`.
Local DKMS version: `9f90d75.1`.

`Makefile` and `LICENSE` are unchanged upstream files. `dkms.conf` is local
packaging; `acer-wmi-battery.c` includes `fix-wmi-buffers.patch` against that
base commit. The patch validates buffers before access, eliminates an unused
response read, and propagates WMI set/readback failures through both sysfs
stores. The existing wire lengths remain unchanged: query method 20 accepts
eight bytes; set method 21 accepts four bytes. No meaning is invented for the
undocumented response/status bytes.

The module is loaded without parameters, preserving the firmware's existing
charge mode. Calibration is never enabled by these configs. There is no
standard `charge_control_*` interface exposed by the audited Fedora host, so
this patch does not replace or unload the active driver. An already-loaded
old module stays in memory until reboot; changing the DKMS build version does
not safely hot-swap it.

Offline validation:

```sh
python3 -B quickshell/tests/test-battery-driver.py
```

The test compiles this actual C source against a fake WMI bus, with guard
pages immediately after response buffers, and exercises short/null/type
responses and failures in both stores. It never loads a kernel module. The
modified module also compiled against Fedora's `7.3.3-300.fc45.x86_64` headers
in a temporary external-module directory. BTF generation was skipped because
`vmlinux` was unavailable; no module was installed or loaded.
