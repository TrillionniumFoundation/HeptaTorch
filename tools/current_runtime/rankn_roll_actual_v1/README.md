# Actual-reference correction for native rank-N roll228

This additive HIA layer corrects two differences found by running the original
4,602 frozen roll recipes on the pinned PyTorch 2.15.0+cpu wheel. It retains all
published `rankn_roll_v1` source, input recipes, analytic reports and the original
actual collector unchanged. The correction is compiled and executed as native
HIA; Python supplies transport, source checks and independent observations.

## What the actual execution established

The fixed upstream commit is
`d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`. The complete original observations
contain 2,820 successes and 1,782 exceptions. All successes have independent
Storage and Version, `_is_view() == False`, `_base is None`, and initial Version 0.
There are 828 successful flatten operations and 1,992 successful explicit-axis
operations. The earlier analytic model incorrectly classified the flatten result
as a public view. The internal `view` calls in `roll_common` do not establish the
public view identity inferred by that model: the generated functional wrapper
uses `AutoDispatchBelowADInplaceOrView`.

The other difference occurs before the CPU numerical kernel. The fixed
non-owning `SymIntArrayRef` conversion rejects any shift below `-2^62`, including
an empty Tensor and a shift later in a multiple-shift list. The complete original
reference has 888 such errors. The old analytic model incorrectly predicted
success for 240 of them; its other 648 refusals had been labelled native signed
subtraction limits. The new reader preserves those original 648 profile labels
and their exact original `RuntimeError` messages while recording that the
corrected implementation now compares them as actual parameter refusals.

The original actual records are never rewritten. In particular, their signed
64-bit arguments are read with Python's exact integer parser. The auxiliary
parameter census is stored as the complete original stdout string; it does not
round-trip these integers through JavaScript numbers.

## Native changes and ownership

Seven new HIA functions are added. An outer dispatcher routes opcode 228 to the
corrected command and preserves the entire previous dispatcher as one renamed
function. Every other one of the 2,121 parent functions remains byte-identical.

`rankn_roll_actual228_argument_bounds` scans every supplied shift after wire
validation and no-AD source lookup, before ordinary argument admission, geometry
allocation or any copy. The two unsigned comparisons reject precisely the
signed range `[-2^63, -2^62-1]`. The inclusive lower bound `-2^62` remains accepted.
Ordinary cardinality, dimension and representation checks then use the original
admission function.

For flatten, the existing native copy kernel first produces its independent
rank-one copy. The corrected descriptor construction retains that copy's Storage
and Version, installs the final geometry and validates the descriptor. It does
not call `to_view_root_retain`. The temporary rank-one Tensor is then released
through the real collection path. The surviving result is the sole Tensor owner
of its Storage and Version. No view flag is cleared after constructing a view,
and no hidden Tensor root is kept alive.

The physical copy kernels, repeated-axis order, memory-format selection,
noncontiguous reads, raw Bool copy rules and IEEE bit copies are inherited without
edits. Source mutation and release cannot change the result. Result mutation
advances only its own Version. The native tests inspect all live Tensor, Storage,
Version, Buffer and geometry ownership rows, so an uncollected temporary Tensor
cannot pass as a merely correct public result.

## Source and build identity

| Source | SHA-256 |
| --- | --- |
| Complete parent2122 | `fabb8559638c029fa98da9aad02eeade9d8912722d01eb4f8ab3dd1b3067b516` |
| Complete common2102 | `ba5b32843df5d62b846b7f34de3d43f311bfa5511561d4ba0dea222b543d50ae` |
| Corrected2130 | `09479e950ff60cebad1c67f2ce99a56de758aa33877f110bf7ba2e2d8fa196a6` |

The composer verifies the complete inverse to the exact 2122 bytes, then the
existing complete inverse from 2122 to 2102. It checks all 2,130 function bodies
for global SSA uniqueness, block argument limits, resolved calls and argument
arity, including the pinned external RNG ABI provider. All seven derived native
bodies must exactly equal their authored `.hepta` files. The upstream supplement
contains the complete original `SymInt.h`, `SymIntArrayRef.h`, two autograd
generators and the original license, with Git blob, size and SHA-256 checks.

```sh
python3 -I -S -B tools/current_runtime/rankn_roll_actual_v1/build.py \
  --parent build/roll228-native-v1/composed/aggregate.hepta \
  --compiler build/reused-pinned-tools/stack-module-compiler \
  --linker build/reused-pinned-tools/generator-session-linker32 \
  --output build/roll-actual2130-native-v1
```

The command creates a fresh partitioned application and uses no old object
files. A successful build receipt only establishes the native build; numerical
and ownership results are separate receipts. The same tests can bind a later
combined image only when it retains the entire corrected native bodies and all
frozen roll kernels and has its own complete fresh build receipt. Execution
results from this standalone image are not transferred to that image.

## Actual differential gate

The required reference directory contains the six complete original collector
artifacts: `report.json`, `cases.jsonl`, both immutable-member inventories and
both process maps. The reader verifies the exact original wheel identity, all
12,567 immutable installed member records, both full library maps, every
reference producer source, all 4,602 original input recipes and both the old
profile census and the corrected census. It requires every accepted success to
have actual input/output mutation and input-release observations.

```sh
python3 -I -S -B tests/rankn_roll_actual_v1/native.py \
  --runtime build/roll-actual2130-native-v1/native/heptatorch \
  --build-report build/roll-actual2130-native-v1/native/build.json \
  --reference build/roll-actual-torch4602-restored-v1/observations/roll \
  --output build/roll-actual2130-full-v1

python3 -I -S -B tests/rankn_roll_actual_v1/capture_audit.py \
  --native build/roll-actual2130-full-v1 \
  --binary build/roll-actual2130-native-v1/native/heptatorch \
  --build-report build/roll-actual2130-native-v1/native/build.json \
  --reference build/roll-actual-torch4602-restored-v1/observations/roll \
  --output build/roll-actual2130-captures-v1
```

The full population remains the original 4,602 recipes with population SHA
`c254082feb64c23ca68264249eb4f7ab8caa490c9242244441f18d45d12288be`.
All 4,602 compare directly with literal actual Torch outcomes; there is no
analytic Tensor oracle and no population-level representation exclusion in this
corrected gate. Original and corrected profile classifications are recorded
side by side in `reference-classifications.jsonl`. Native errors compare wire
status 7 and complete rollback; the wire does not expose Python exception class
or message text, which remain preserved in the original reference.

Every successful native result is checked for complete geometry, public query,
logical bytes, all physical storage bytes, root identity and Version. The source
is mutated, released, and the result is mutated and released. Every final Owner
population must be empty. A second pass checks every stored raw request/response,
process exit and EOF, every compressed original Owner payload, and whole Owner
bytes plus pointer identity for every failed transaction.

The separate controls retain 150 malformed-protocol/handle refusals, 12 late
transaction rollbacks, 32 no-AD refusals, three declared representation refusals,
and the full 262,144-element Bool flatten boundary. Six additional children have
an observed 20 MiB address-space limit; each must produce an actual allocation
failure, recover with a complete 4,096-element copy in the same child, and reclaim
every owner.

A separate 72-case actual probe establishes the exact signed-SymInt boundary for
all six dtypes: scalar flatten, empty Tensor with an invalid axis, matrix flatten,
and a heap-range value in the second shift. It observes `-2^62-1`, `-2^62` and
`-2^62+1`: 24 errors and 48 successes. Its complete 38,173-byte stdout and
authoritative exit-0 terminal record are retained, and the native control replays
every result byte, layout, release and rollback. This probe does not extend the
original frozen population and does not claim that full wheel custody was
repeated for that separate process.

## Limits

This is a bounded CPU no-AD roll implementation for dtype IDs 0, 1, 2, 4, 5 and 6,
rank at most 64, at most 64 shifts/dimensions, a flattened temporary dimension
at most 262,144, and aggregate copy work at most 16,777,216 elements. Existing
geometry and output-stride bounds remain enforced. The three representation
controls are distinguished from actual Torch parameter errors. Gradient inputs
remain explicit refusals, including a view whose retained root has AD state.

This layer does not implement roll backward, every PyTorch API variant, other
devices, arbitrary strides or the complete PyTorch contract. Full rewrite,
unbounded runtime qualification and automatic inheritance of parent test results
remain false. The compact files in `reports/` bind the exact build, actual native
gate and complete capture audit; their larger original artifacts remain in the
persistent build directories named above.
