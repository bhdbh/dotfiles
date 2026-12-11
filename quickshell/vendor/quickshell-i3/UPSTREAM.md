# Quickshell I3 pointer lifetime fix

Upstream: https://github.com/quickshell-mirror/quickshell

Commit: [`d4c92973b53d9fa34cc110d3b974eb6bde5b3027`](https://github.com/quickshell-mirror/quickshell/commit/d4c92973b53d9fa34cc110d3b974eb6bde5b3027)
(`i3/ipc: ensure monitor/workspace pointers are nulled on destroy`, 2026-04-09).

`pointer-lifetime.patch` is the unmodified upstream commit patch, including
its author metadata. SHA-256:
`202e7e939180030875d4a571d62984b9ead2fb520510d912c9a03193456828a4`.
`LICENSE` (LGPLv3) and `LICENSE-GPL` are copied unchanged from the audited base
revision `dacfa9d`. `SHA256SUMS` covers all three artifacts.

The patch passed a dry run without conflicts against all five upstream files
at `dacfa9d`, corresponding to the Fedora package revision audited here.
This is source compatibility evidence, not a build of the Fedora SRPM or a
proof that a running process has been fixed.

## Diagnosis

Installed package during the audit:
`quickshell-0.2.1^git20260209.dacfa9d-5.fc45.x86_64`.
Four SIGSEGV exits occurred during the boot inspected, at 2026-11-16 04:13 and
19:34 and 2026-11-17 00:25 and 00:55 (America/Sao_Paulo). Three available cores
shared the stack `I3Workspace`'s bindable name → `I3Monitor::updateFromObject`
→ `I3IpcController::onEvent`. The last exit was after the current QML files'
modification times.

In the base revision, `monitor.cpp:38-44` dereferences `bActiveWorkspace`;
`controller.cpp:128-130` can delete a workspace without clearing every
monitor's pointer. The linked upstream fix connects each object's destroyed
signal and clears both monitor→workspace and workspace→monitor pointers. It
is also present in upstream tags v0.3.0 and v0.3.2. The mechanism matches the
observed stack strongly; no new crash was induced in the active session.

## Next controlled step

Backport the pinned patch to the Fedora package source in an isolated build,
or select a Fedora package whose source includes it. Check the exact SRPM's
patch stack; matching the abbreviated upstream revision alone does not prove
that downstream patches are identical. Do not use a QML timing workaround as
a substitute for the pointer lifetime correction.

Read-only source verification:

```sh
python3 -B quickshell/scripts/verify-i3-source.py /path/to/quickshell-source
```

The script checks artifact hashes and source destruction hooks. If the hooks
are absent it only runs `git apply --check`, reports that the fix is missing,
and exits nonzero. It never patches files, starts a process, or contacts the
session. Reading source is not verification of an installed binary.

After building the candidate binary separately, run the existing monitor test
with an explicitly selected test binary in an isolated headless compositor;
add repeated workspace rename/delete and output disable/enable cycles. Verify
that both pointers clear when their targets are destroyed. Only after that
should a separately authorized package activation be considered. Actual TTY
and physical hotplug remain a later, controlled validation requirement.

The bar QML, `PowerProfiles` confirmation/rollback and DKMS driver are preserved.
Neither an upgrade nor a package rebuild was applied to the host.

Primary sources:
- [Audited monitor.cpp](https://github.com/quickshell-mirror/quickshell/blob/dacfa9d/src/x11/i3/ipc/monitor.cpp)
- [Audited controller.cpp](https://github.com/quickshell-mirror/quickshell/blob/dacfa9d/src/x11/i3/ipc/controller.cpp)
- [Fix in v0.3.0](https://github.com/quickshell-mirror/quickshell/blob/v0.3.0/src/x11/i3/ipc/monitor.cpp)
