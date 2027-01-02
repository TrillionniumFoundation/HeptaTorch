# LinearLR: HIA implementation and completed source/build evidence

This isolated candidate adds native HIA LinearLR arithmetic. The existing StepLR command receives one version-3 dispatch prefix; all other 4,647 old runtime bodies and all old public signatures are unchanged. Twenty private HIA functions implement typed factors, chained and explicit epochs, exact signed-integer comparisons and ratios, and ordered binary64 arithmetic. Only unit26 and the existing normalization-math unit change. All fourteen original source/native limits remain unchanged.

The client adds `LinearLR` to the scheduler module and its export list. The previous shared scheduler, StepLR, ExponentialLR and optimizer class bodies remain byte-identical. The other fourteen client files are unchanged. Epoch/step counters and numerical LR updates execute through native command61131; Python retains object behavior, validation and transport.

## Actual completed observations

* New complete source recovery76362: all113 members, original64 source/SSA gates PASS; runtime16,205,748 bytes, SHA256 d4a09509201e8e11208a264f87f1feae13e794eca193b225d15427aa8fda951b; 4,668 functions,45,281 blocks,214,915 instructions,64 units. CPU10.569279 and wall11.167359222 seconds.
* Original scalar component execution30165: all122 cases PASS, including66 value cases,36 exact mixed comparisons and20 integer ratios. These compare against fixed CPython scalar expressions, not an executed Torch optimizer. CPU4.017739, wall19.169127640 seconds, original90/120/150/2GiB and20M VM instructions per case.
* Client source94884: full15 files and whole-module inverse PASS.
* New native4568:64 original compiler invocations plus one original linker invocation PASS;114.393503680 seconds. Image16,355,328 bytes, SHA2566ebe6e2fec618af4680d9b8dff56f8893da7f0214b64841a331acd545f719c3e.
* Independent MACHINE85422: all64 objects,27,453 imported-call occurrences, complete original startup and full stack proof PASS. Required stack471,744 bytes; image headroom421,888 bytes. OuterCPU7.888156,wall8.565902321 seconds.
* Independent capsule readback75847: every425 ZIP member/424 original files,36,305,650 decoded bytes, all CRC/SHA/Git/DEFLATE EOF and restored113 pins PASS.

## Complete portable source/evidence recovery

`python3 -I -S -B RESTORE_SOURCE_VM_CLIENT.v1.py --frozen source-custody-v1 --output /absolute/new-directory`

The complete package is then `restored/source-recovery-v2/result/package`, its complete original ENTRY is alongside it, the new client is `restored/client-source-v1/client/heptatorch`, and all122 original VM cases/full compressed traces and original process records are restored. The18 parts reconstruct the exact6,718,714-byte ZIP; no online dependency is needed by this recovery entry. Original generator/constructor controls and whole forward/inverse source relations are included.

## Scope and preserved history

The earlier source execution47408 was observed successful, but its `/tmp` files disappeared during executor reset before its original REPORT/TERMINAL bodies reached Git. This delivery preserves that loss explicitly;76362 is a distinct recovery execution. No old physical identity or missing original record is fabricated. The earlier native preparation typo failed before launching a compiler and remains recorded.

Native and machine observations are local diagnostics with the original600-second stage,120-second tool,4GiB per-process and all14 caps; they do not establish aggregate cgroup enforcement, native application behavior, whole Owner qualification, complete SOURCE admission or full PyTorch compatibility. The core includes the full machine proof and original build/report but the full native binary/output custody is a following delivery. The isolated fixed Torch24 and native public API cohort have separate identities and ledgers; no public API PASS is claimed by this core. Tensor learning rates and Python integers outside the stated bounded protocol remain outside this candidate's demonstrated domain. No damaged Owner or malformed-wire experiments are part of this work.
