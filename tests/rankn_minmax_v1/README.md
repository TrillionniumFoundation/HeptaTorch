# Actual Torch / native HIA minimum and maximum gate

This package fixes **1,029 input cases and 2,058 actual minimum/maximum
queries**, including 2,048 successes and ten incompatible-broadcast errors.
`inputs-lock.json` binds the entire ordered population, physical input bytes,
case generator and inherited helpers. Expected result bytes, output layouts,
dtype promotion and domain errors come from an executed pinned Torch process.
The native harness never imports Torch or supplies a host tensor model.

The complete gate passed on the cumulative CLI's cold-built 2,527-function
image: **598,784 compared elements, 8,471 frames and 11,505 complete Owner
observations across 67 clean sessions**. All 2,058 actual queries, 33
protocol/transaction refusals, 12 gradient-domain refusals, 1,033 stale-input
rollbacks, eight real allocation failures and eight smaller recovery calls
passed. The source and native image remained unchanged throughout execution.

The earlier independent cold build also passed a selected 12-case/24-query
diagnostic with 1,142 compared elements. Its complete records remain separate
from the full run. The full gate has no case-selection options and was
actually executed on the final CLI image; no earlier result was transferred
as qualification.

## Fixed population

| Population | Cases |
| --- | ---: |
| Every one of six dtypes at every rank 0–64 | 390 |
| All 36 ordered dtype pairs in four rank-zero categories | 144 |
| All dtype pairs with a left inner-stride-two operand | 36 |
| All dtype pairs with a right gapped operand | 36 |
| All dtype pairs at conversion boundaries and nonfinite values | 36 |
| Signed zero / NaN vector prefixes and scalar tails | 100 |
| Promotion before iterator geometry, including broadcasts | 144 |
| Channels-last / channels-last-3d, including gapped storage | 24 |
| Empty broadcast output layouts | 24 |
| Singleton extreme strides | 24 |
| The same public input supplied twice | 24 |
| Transposed inputs retaining released public roots | 24 |
| Every raw Bool byte in dense, stride-two and gapped inputs | 12 |
| Every 16-bit F16/BF16 word, with two operand patterns | 4 |
| Deterministic raw F32/F64 bit inputs | 2 |
| Actual incompatible-broadcast errors | 5 |

Each case invokes both actions. Neither tolerances nor NaN equivalence are
used. Every physical byte, logical byte, shape, stride, offset, dtype and
Version is compared against the literal actual result.

The native controls additionally require 33 protocol/transaction refusals,
12 explicit gradient-domain refusals at ranks 0, 5 and 64, request-local
handle success, and stale-input rollback after every case. They verify option
admission before invalid handles; invalid kinds and forward references;
mutation, allocation or release followed by a later failure in the same
transaction; and full Owner-byte/pointer/length restoration.

Eight real allocation failures run under an observed 24 MiB child address
limit. Both actions are exercised at four allocation stages: the first
conversion, the second conversion after a successful first conversion, the
output after both conversions, and a same-type output. Every failure must
return status 3 and restore the entire Owner. Each pair is followed by an
actual smaller two-query recovery; no identical-large-request recovery is
claimed.

## Execute

Run from the repository root and use fresh output paths:

```sh
python3 -I -S -B tests/rankn_minmax_v1/collect_reference.py \
  --python /absolute/path/to/torch-reference/bin/python \
  --output /absolute/path/to/fresh-minmax-reference

python3 -I -S -B tests/rankn_minmax_v1/run.py \
  --binary /absolute/path/to/minmax2527-build/native/heptatorch \
  --build-report /absolute/path/to/minmax2527-build/native/build.json \
  --parent-source /absolute/path/to/exact2506/aggregate.hepta \
  --reference /absolute/path/to/fresh-minmax-reference \
  --output /absolute/path/to/fresh-minmax-native
```

The reference launcher preserves the virtual-environment executable path,
uses `-I -B`, captures complete stdout/stderr and exit/EOF/timeout state, and
serializes access through `build/strict-oracle.lock`. The collector fixes
AVX2 and one intra/inter-op thread. It checks Torch 2.15.0+cpu at git
`d0f2af8b66b20da4baa50644c0cd3f887a2eae2e` and the full hashes of the loaded
official `torch/__init__.py`, `_C` extension and `libtorch_cpu.so` before and
after collection. It records process maps and every producer file. This is
loaded-member custody; the package does not claim a full installation audit.

The reader validates complete gzip EOF, the whole observations hash, the
unique ordered case census, every action, the process terminal, captured
producer bytes and the locked success/error populations. The native binding
recomputes the entire HIA composition and its inverse to exact2506, then
reuses the complete original build reader for every native unit, toolchain
snapshot, process stream, linked object and ELF. The default source identity
is `8cc11c0cf49f3f3d11d36eeffad0ae3e901c8a7d0002d60a074038f7d86bfbb1`;
the first two independent cold builds both produced ELF
`bed909136ff7f3510550ab2fc01fd3a16edb01bb670356844019d18a8288ba2b`.

Every native session retains raw request/response and process streams plus
complete Owner snapshots in a content-addressed store. The checks require
independent result Storage and Version, unchanged inputs and retained roots,
correct results after both public inputs are released, absent temporary
conversion owners, and complete reclamation after result release. Normal
cases use batches of 16 so the source and handle populations are bounded.
`converted_operands` counts conversions on successful calls;
`conversion_candidate_operands` records the per-case dtype difference count,
including shapes rejected before any allocation.

## Execution evidence

`evidence/result-v1.json` records compact identities and exact scope. The full
actual reference is `/tmp/HeptaTorch-minmax2527-reference-v1` and the full
native execution is `/tmp/HeptaTorch-minmax2527-native-v1`. The supervisor
preserves complete outer streams, resource checks, all original producer
identities and phase outcomes at
`/tmp/HeptaTorch-minmax2527-full-supervision-v1`. These paths identify the
original execution, not portable repository inputs. Complete checkpoints
retain the raw streams, all 6,220 unique Owner images and their 15,135
compressed blocks; the 11,505 observations represent 8,075,301,264 cumulative
uncompressed bytes. Archive persistence receipts are recorded separately
from numerical qualification.

The complete checkpoint is
`HeptaTorch_Minmax2527_CompleteCheckpoint_20261216.tar.gz`, 63,505,777 bytes,
SHA-256 `21122bcd5ca0650fa8eed1679532d4081452409f7bb293d0aac86dccd36ea34e`.
It includes both complete cold builds, the exact parent, all original
reference/native streams, the initial diagnostic, the original 37-file
producer snapshot, exploratory probes and both parser-diagnostic attempts.
All 22,723 files were read back with exact bytes/modes/hashes; the directory
census, gzip CRC/EOF and unchanged original trees also passed. Its full
manifest and readback receipt are separate checkpoint files.

Failures preserve their fresh execution directory and traceback. Correcting
a source or harness defect requires a new attempt; expected output bits are
never weakened to accept a mismatch. This forward-only CPU extension does
not add backward and does not establish a complete PyTorch rewrite.
