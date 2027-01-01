# Current HIA release cold build

This workflow restores the complete current88f4 offline release, then runs the original source, toolchain, 64-compilation plus one-link, and complete 64-object machine stages on that installed source. Each formal stage retains the original observed systemd limits: 4 GiB, 600 seconds, no CPU quota and the original stage nice value. The 14 compiler/linker limits and every computation algorithm remain unchanged. Only exact source populations, physical control paths and complete identity pins are rebound with a checked whole-source inverse.

Preparation retains the original 2 GiB /120 CPU /180 wall seconds envelope and the original resource observer's service-name grammar. It installs from committed transport parts; no historical artifact is fetched. Every stage launcher recomputes and checks all derived controls before replacing itself with the original CI controller under the same service PID.

The final reader verifies all complete original stage reports, streams, 64 objects and machine proof, and compares every byte of the newly compiled executable with the installed release. Original input and output records, complete source, toolchain, image and every failure prefix are retained in the Actions artifact. A local source/control preflight is separate from the actual systemd-qualified runner result. The workflow runs on relevant main pushes, first attempts only, and does not cancel an in-progress run.

Full PyTorch qualification and original source job 11116 are unchanged by preparing or triggering this workflow. Current release usage is documented in `runtime/current88f4_release_v1/README.md`.
