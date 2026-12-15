# Native Add storage-pool growth controls

This suite uses the fixed 2,281-function HIA image and the complete original 92-case Add gate. It consumes real free storage with live padding tensors, lowers only the owned child's soft RLIMIT_AS limit, verifies a successful old-size Owner clone, observes a larger make_trial mmap returning actual ENOMEM, compares every committed Owner byte, restores the original limit and retries the identical command.

The machine-code binding is image-specific. An export-only symbol build has an identical complete code section and all original relocations. The observed caller return is make_trial offset 190; the syscall return address is 0xc22a5c. The session observer does not alter native code, registers, memory or results.

`run.py --mode native` records the original principal files, complete Owner CAS, actual syscall records and all six proc stages. `--mode replay` reconstructs every original gate operation from those recorded files and independently decodes every syscall's complete raw entry and exit records. Both modes preserve the original 92-case denominator and original numerical, rollback, version, edge and release predicates. The supplied fixed build/reference paths and --scope original92 are explicit inputs; neither mode imports Torch for new numerical expectations.

`probe_two_targets.py` passed one complete original case with both Add-first and Add-repeat growth controls. The original92 run is recorded separately; its source checkpoint does not grant final qualification before both native and pure phases succeed. Original 35-group regression credit and full PyTorch contract closure remain zero for this supplemental suite.
