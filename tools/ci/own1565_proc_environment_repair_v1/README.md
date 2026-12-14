# Independent validation of the proc EOF repair

This package validates the corrected CI environment reader on a fresh Ubuntu runner. It does not rerun SOURCE, cold compilation, Tensor/native or Torch code. The old product CI run 49344264769 remains failed.

The original unbuffered proc_text performed one positive-size read. Complete original evidence shows that its recorded maps prefixes produced exactly two final compatibility differences. The complete original environment package is Git 36d3e966868b937922de091c12a9d37f7f391c81. The repair changes only proc_text in ci_common.py; the other 23 functions are byte-identical. environment_witness.py and the existing artifact installer change only their exact common SHA. Their complete before/after texts and inverses are included.

The independent runner performs the original fixed Python, stdlib and host-tool content checks. It installs the two already observed compiler/linker byte strings from the verified original 23-file witness ZIP and hashes them; it never executes them. Two separate isolated Python children invoke the complete unchanged runtime_identity implementation using the repaired common module. Passive open tracing delegates each read to a real unbuffered file and records every request and its actual EOF. Both entire new compatibility dictionaries, including all mapped libraries, must be exactly equal. The historical incomplete map list is retained as evidence and never reclassified as a complete baseline.

The original /usr/bin/python3.12 content pin and all other non-map compatibility fields remain fixed. Actual initial and final free disk space must each satisfy the original 16 GiB gate. The new environment-only service is bounded to 300 seconds, CPU 100%, 512 MiB and zero swap through systemd/cgroup v2, and checks its actual cgroup values. Original product budgets and controls are unchanged.

## Outputs and failure behavior

Every child has original stdout, stderr and launcher metadata. Both complete runtime JSON reports, stdlib manifests, maps, CPU/memory/cgroup text and read-call traces are retained. A complete final census is printed to the original Actions log; all new file bodies are sent in SHA-bound base64 chunks. The 23 original archive member bodies and two installed tools are explicitly marked as known fixed originals, each fully reread and matched to the frozen original artifact. Their original carrier and full 23-member manifest are included in this source package.

Failed assertions retain partial evidence and return nonzero. Timeouts retain their actual output and EOF boundary. The old failed run is never rerun or updated. A successful new validation reports only PASS_INDEPENDENT_REPAIRED_ENVIRONMENT_READERS_ONLY; it creates no product qualification.

The workflow triggers only on a push to codex/hia-native-20261210-closure affecting this workflow or source directory. There is no dispatch or tag trigger. In-progress runs are not canceled by the concurrency group; GitHub can replace an earlier pending run. The workflow uses the existing pinned checkout and upload-artifact actions. It performs no H or SSH call.

## Execution status

This is a complete draft for ROOT review and a future push. No new CI run, ref update or remote process is performed by generating the package. The separately frozen real Linux short-read regression proposal is 40b1746344ef1798cc26abbcb8cd639339007041; ROOT manages its actual result independently.
