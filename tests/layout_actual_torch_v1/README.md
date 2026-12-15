# Actual fixed-Torch layout reference, 6480 cases

The original collectors from commit
`8a51b45ba48d11ee6008c8c3ad8c3235acb77a8b` executed on the existing private
Linux x86-64 CPython 3.12 installation with the fixed official Torch 2.15.0+cpu
wheel, AVX2 dispatch and one thread. This reference package performs no native
HIA numerical execution.

| Original collector | Actual cases | Result |
| --- | ---: | --- |
| expand225 | 2676 | `PASS_ACTUAL_PINNED_TORCH_EXPAND_REFERENCE` |
| repeat226 | 2004 | `PASS_ACTUAL_TORCH_FINITE_REFERENCE` |
| unfold227 | 1800 | `PASS_ACTUAL_TORCH_UNFOLD_REFERENCE` |

The manifest binds all 16 original collector, custody, supervisor, wheel-anchor
and upstream source files. Before and after execution the driver verified
12567 immutable installed wheel members and independently hashed all 17482
private interpreter files. All byte and mode inventories remained unchanged.
The private installation and original wheel were not modified or transferred.

External durable job `1a2792cffac-10ced-1d067` finished with exit zero, complete
durable stdout and stderr, no timeout and confirmed terminal publication.
Every supervised phase retains complete original stdout, stderr and its
process receipt. Actual libtorch mappings and all observations are retained.
Successful reference collection does not imply that a native image matches it.

## Complete original archive

`evidence/layout-actual-torch6480-v1/complete.tar.gz` contains 59 original files,
32736676 original bytes and an embedded manifest. Its compressed size is
5540838 bytes, SHA-256
`0f4d617d1c2061f1240a2888b4ec91cb1f65f407354b79686a12f355f145ed41`.
The independent `files.json` has 17191 bytes, SHA-256
`e19759a174b5c8750f5d4f2d445b7142df7c2323b22e0862a4e838309a2d85f8`.

`archive.py` re-read every archived body against its original. `transfer.json`
retains the immutable remote version, 85 archive chunks, two sidecar transfers
and actual terminal observations. After reassembly, the entire archive hash
was checked and every member was length/hash/mode checked and read back from
its restored file. `receipt.json` and `restoration.json` preserve these steps.

Restore into a new directory from the repository root:

```sh
python3 -I -S -B tests/layout_actual_torch_v1/restore.py \
  --transfer evidence/layout-actual-torch6480-v1 \
  --output build/actual-layout6480-restored
```

The restored `observations/expand`, `observations/repeat` and
`observations/unfold` feed their original native differential runners. Those
runners separately bind the actual HIA source, ELF and complete build. The
original input populations, actual outcomes and comparison predicates remain
unchanged. Full PyTorch compatibility and full HIA rewrite completion remain
open.
