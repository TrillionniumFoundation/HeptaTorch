# Actual-Torch rank-N any/all qualification

This gate executes the native opcode60019 against a fixed actual Torch CPU
reference. It covers `torch.any` and `torch.all`, flattened or over one signed
dimension, with both `keepdim` values, all ranks0–64 and the six public dtypes
F32, Bool, I64, F64, F16 and BF16. Every expected result comes from the recorded
Torch process. The native implementation is described in
[`tools/current_runtime/rankn_logical_reduce_v1`](../../../tools/current_runtime/rankn_logical_reduce_v1).

## First complete result

The first cold build and first full native gate both passed. The compact receipt
is [`evidence/result-v1.json`](evidence/result-v1.json).

| Check | Observed result |
| --- | --- |
| Input cases | 959 |
| Actual Torch queries | 9,080 |
| Successful queries | 8,984 |
| Invalid-axis queries | 96 |
| Compared Bool elements | 621,220 |
| Retained views | 18 |
| Requires-grad input leaves | 3 |
| Protocol and rollback controls | 35 |
| Stale-input rollbacks | 960 |
| Genuine allocation refusals | 2 |
| Smaller recovery calls | 8 |
| Native frames | 14,021 |
| Complete Owner observations | 15,990 |
| Clean native sessions | 62 |

The complete source is
`c30f09ad43576e5e899a2000c10a7767b627586c7f08576e11520fc663ca4f69`
(2,462 functions). Its native ELF is
`fb90f6b87e3ad281dc407c3183e04f4781ae7b2b4d518c495b1082bc18de6315`,
compiled from 44 fresh units. This receipt qualifies that exact image. A later
combined image requires its own actual execution of the unchanged predicates.

## Corpus and ownership checks

The corpus includes every rank for each dtype; contiguous, permuted, gapped,
overlapping and broadcast layouts; six empty-shape families; positive and
negative axes; scalar dimensions0/-1; signed zeros, infinities, NaNs and I64
extremes; and all-false, all-true and boundary-position patterns around common
vector lengths. A reduced extent of zero must produce the actual empty identity,
while a nonselected empty extent must produce an empty output.

Truth classification is also checked separately for every one of the65,536 raw
F16 words, every one of the65,536 raw BF16 words, all256 Bool bytes and F32/F64
exponent and fraction patterns. These inputs have shape`[word_count,1]` and reduce
axis1, so each raw word produces an independently checked Bool result. This
avoids masking a classification mistake behind one aggregate truth value.

For every successful query the harness verifies exact values, shape, strides,
dtype, fresh Tensor/Storage/Version ownership and source immutability. Retained
view roots and earlier outputs remain intact. Releasing inputs must leave the
independent result readable. The three requires-grad inputs are read without
adding a gradient or saved-input edge to the Bool result.

The control population covers malformed options, option/handle admission order,
wrong handle types, request-local handles, late rollback after allocation,
rollback after release or legacy mutation, and stale handles. Legacy118/119
still reject the tested rank5 inputs. Complete Owner bytes are recorded through
the content-addressed observer; the first run retains11,428,003,424 cumulative
observed raw bytes using35,451,808 compressed block bytes.

Both logical operations encounter a real allocation failure under a24MiB
address-space limit. The input has a tiny overlapping physical storage and
shape`[4096,4096,1]`; reduction over axis2 requests16,777,216 output Bool bytes.
The allocator returns status3, the entire Owner rolls back, and eight smaller
queries subsequently succeed. This proves smaller-request recovery; it does not
claim that the identical failing request later succeeds.

## Reference and reproduction

The fixed oracle is Torch`2.15.0+cpu`, git
`d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`, with AVX2 and one intra-op and
inter-op thread. The collector verifies official loaded-member hashes before
and after the calls and captures process maps, stdout, stderr, EOF and exit
status. This is loaded-member identity evidence, not full wheel-installation
custody.

```sh
python3 -I -S -B tests/rankn_logical_reduce_v1/collect_reference.py \
  --python /absolute/path/to/fixed-torch/bin/python \
  --output /new/absolute/reference-directory

python3 -I -S -B tests/rankn_logical_reduce_v1/run.py \
  --binary /absolute/path/to/native/heptatorch \
  --build-report /absolute/path/to/native/build.json \
  --reference /absolute/path/to/reference-directory \
  --output /new/absolute/native-test-directory
```

For an explicitly selected later combined image, add
`--expected-source-sha256` with its complete source hash. The binding checks the
whole physical native build, all six new kernels, all25 pinned native dependency
bodies, the five exact constructor specializations and the complete dispatcher
wrapper. A later dispatcher alias is accepted only if its complete body equals
the original wrapper after normalizing the function symbol. The optional F64
compatible-preserve profile can therefore be composed last without modifying
this gate.

The first reference observations hash is
`159b5a981d32153649c2e114c17c5aa591b581280662cce14fcebaf07810186a`;
the generated case population hash is
`77e2eb88059ea21dffc3bbcaedfc2463a13ca51d916f9e2c8be44f63487cbcc6`.
Complete process transcripts, producer snapshots, Owner blocks and cold-build
artifacts are retained outside Git as execution checkpoints. The compact public
receipt records their primary report identities. Private Library identifiers
are excluded from public files.

Dimension lists, out variants, additional dtypes and accelerator execution are
outside this gate. The default runtime is unchanged, and this bounded result
does not establish completion of a full PyTorch rewrite.
