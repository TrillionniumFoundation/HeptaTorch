# Actual Torch / native HIA minimum and maximum gate

This package fixes **1,029 input cases and 2,058 actual minimum/maximum
queries**, including 2,048 successes and ten incompatible-broadcast errors.
`inputs-lock.json` binds the entire ordered population, physical input bytes,
case generator and inherited helpers. Expected result bytes, output layouts,
dtype promotion and domain errors come from an executed pinned Torch process.
The native harness never imports Torch or supplies a host tensor model.

The first cold-built 2,527-function image passed a selected 12-case/24-query
diagnostic: 1,142 compared elements, 22 successes, two actual broadcast
refusals, 98 frames and 133 full Owner observations. It covered all six dtypes,
rank-zero promotion, mixed stride-two geometry, two conversion temporaries,
F16 vector/tail NaNs, same-input aliases, rank-64 retained views, empty
outputs, signed I64 values and all 256 raw Bool bytes. That result does not
claim the complete population or allocation-failure gate has passed. The
complete gate is executed separately without case-selection options.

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

Failures preserve their fresh execution directory and traceback. Correcting
a source or harness defect requires a new attempt; expected output bits are
never weakened to accept a mismatch. This forward-only CPU extension does
not add backward and does not establish a complete PyTorch rewrite.
