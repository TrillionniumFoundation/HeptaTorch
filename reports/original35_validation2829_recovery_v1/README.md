# Complete recovery of the original 35-gate validation inputs

All 2,829 original files, totaling 708,963,896 bytes, were recovered from the
immutable validation tree at commit `a626a7d368b6ffc3440fbeb1bffc5db7ffc6df5a`.
The complete Git tree is `1ecf4a6266a0f580cdd93d4cf43eba8dec5ef544`.

The single hosted export run `50050148245`, job `154294203926`, completed
successfully. It used the unchanged complete validation reader and preserved
every original source byte, Git blob identity and mode in six transport parts.
The combined 538,708,368-byte XZ archive has SHA256
`bfd7381467b62cbd4d3f437c3a1bcb5e0727ce9ffb3a0b912af2538a9ebf743d`.

The complete six artifact ZIPs and summary ZIP were downloaded, checked in full,
saved once to Library, then reread in full after saving. The receipts contain all
seven Library IDs and exact hashes. The subsequent local restoration checked
every tar member against the fixed Git tree, preserved every file mode, matched
the hosted whole-file census and consumed the XZ stream through its checksum and
EOF. The unchanged original reader then ran as a separate process, exited zero,
and reported all 2,829 files matched with no missing or mismatched input.

`hosted-complete-report.json.gz` contains the original complete 2,090,011-byte
export report (SHA256 `5cc499ab75964f6b7401202ae3b22203a30fec27debec75b173e81f0bc0fea6f`).
`complete-restore-report.json.gz` contains the full 792,140-byte local report
(SHA256 `aa64c025af59d31b6f1cfc90f75b30dfc8bd2893c56380db2d5087185483efe6`).
All original reader process request, stdout, stderr and terminal files are
included. The executed download and restoration producers are preserved as exact
source. Signed download URLs are transient transport inputs and are not retained
in this repository; the permanent Library IDs identify the complete bytes.

The restored local tree is
`/tmp/root-original2829-hosted-recovery-c10d-v1/restored-fixed-validation`.
The seven saved Library files can restore it after a workspace reset. This
removes the missing-original-input blocker for the 35-gate integration work.
It does not transfer historical numerical PASS results to a new native image.
No HIA runtime or Torch execution occurred in this input-recovery job; actual
same-image numerical, Owner, source and entry-ABI gates remain separate.

The adjacent independent review records the full source review of the new
original-process identity observer used by the seven resource recipes. Its
identity population is obtained from the original live client and complete
transport bytes, independently of the hardware trace it later checks.
