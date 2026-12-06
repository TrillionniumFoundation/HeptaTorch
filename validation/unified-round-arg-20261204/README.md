# Common853 native execution

The exact combined nearest-even-round and floating-arg image passed all 13
selected suites. Both independent cold builds generated identical hashes for
all 16 native objects and the complete executable.

| Result | Actual execution |
| --- | ---: |
| Original finite matrix cases | 12,321 |
| Round result elements within its 120 cases | 194,602 |
| Actual address-space exhaustion and identical-request recovery controls | 21 |
| Additional mixed same-frame pipelines | 5 |
| Native operations across those mixed pipelines | 20 |
| Protocol frames across the full selected run | 124,766 |

The matrices retain expected refusals as well as numerical successes. They
include round, floating and integer argmin/argmax, scans, count-nonzero,
six-dtype any/all, integer product/extrema and the common CPU suite with
square backward. The five mixed pipelines execute round → argmax → cumsum
→ count-nonzero, compare all physical intermediates, and verify owner
rollback and output survival after input release.

Source SHA-256:
`e5450f4d29c611cd3d857a9ec872cd8d28d2abb18ee7c8ed188a04c82940a9fd`.
Native ELF SHA-256:
`e31fc0b004afae753b12ba0f0421c9fdadbc55d1b4ccdd1ea0848cc2c4518eae`.

`summary.json` indexes the suite results and exact receipts. The separate
first-build round replay also passed 120 cases and five OOM controls; it is
retained separately and excluded from the totals above.

The 12 ordered `evidence.tar.xz.partNNN` files contain the complete 35,435,528
byte archive. Its SHA-256 is
`eed1d21d0201ac57f7f3fdaf4f5778132a053312d289e1ef31c8f98c5e68a912`.
The package retains both complete cold builds, their tools and inputs,
the complete compressed raw suite directories, process logs, protocol
transcripts, owner captures, oracle records, source snapshots, and negative
source-admission controls. Every outer archive member and every nested
suite member was read back and checked against its byte count and SHA-256.

Run the non-executing archive reader with:

```sh
python3 -I -S -B tools/current_runtime/unified_round_arg/verify.py \
  --evidence validation/unified-round-arg-20261204
```

This execution qualifies the stated finite CPU profile. It does not assign
complete PyTorch declaration, derivative, or subsystem acceptance.
