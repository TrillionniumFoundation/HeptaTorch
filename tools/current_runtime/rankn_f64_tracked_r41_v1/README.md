# Native F64 rank-N tracked views and self-multiplication

This package restores the complete v18 native HIA source against the fixed
capacity basis at commit `213155c52b91337599487b30ba97eb269785e9f6`.
One cold-built image passes every population below.

| Population on the v18 image | Actual result |
| --- | --- |
| Original frozen tracked-view suite | 32/32; lifetime and full wire replay pass |
| Original multiview suite | 8/8; lifetime and full wire replay pass |
| Independent F64 regression | 16/16; lifetime and full wire replay pass |
| External seed admission | 6/6; lifetime and full wire replay pass |
| Original-reference reduction relation | 6/6; exact binary64 bytes, lifetime and replay pass |
| Self-multiplication | 16/16; lifetime, replay and 12 additional protocol refusals pass |
| Original legacy population | 2,130 numerical cases and 14 protocol controls pass; 358,756 fields |
| Paired launcher | 4 real native sessions and 2 startup refusal controls pass |

Native image SHA256:
`47da824a07a5a22713c8370d521a9a284ec57f300f48c933985a0f67f8873960`.
Complete HIA aggregate SHA256:
`4ba57cbd675bbf778b7efa34b706b4928d0678ea237549a31c3d648aff0c9b52`.
All 42 native objects are compiled afresh and linked once, using the existing
compiler, linker, source checker, stack checker and fourteen original limits.

## Build and use

The [complete public entry](../rankn_f64_entry_r41_v1/README.md) restores the
exact toolchain, source and thirteen-module client, performs a cold build,
executes every population above, and installs a source-matched launcher:

```sh
make native-f64-rankn-reproduce
python3 build/rankn-f64-r41/python.py build/rankn-f64-r41/example.py
```

The output directory must be absent. Select another location with
`HT_F64_RANKN_OUTPUT=/absolute/new-output`. The entry documentation covers an
explicit compiler/linker pair and the tested `proc-stat` supervisor mode for
Linux environments without the procfs children interface.

## Native behavior

Tracked F64 `as_strided` views use the correct eight-byte storage width through
address calculation, allocation, scatter, overlap normalization, accumulation,
finite checks and retained-gradient copying. Leaf gradients accumulate in the
same public object. Retained nonleaf gradients receive a fresh binding, while
held older gradient aliases retain their bytes. Public release preserves
dependent views and validates roots before removing tensor rows. Setting a
supported gradient to `None` follows native unbind and collection.

External seeds pass complete public descriptor, root, Storage and Version
checks. Finite-value admission visits logical addresses: unused NaN storage
gaps are allowed; logical NaNs are refused before mutation. Supported
noncontiguous seeds have at most two nonunit axes. The first reduction uses
actual seed strides; later reductions use contiguous scratch. This preserves
the fixed upstream summation order, including the gapped case whose exact
first output starts with `e0b2f80f6de13240`.

The self-multiplication node saves two real operand/version edges and computes
two separately rounded VJP contributions before addition. The qualified
domain is F64 rank 5 through 64, the same tracked `as_strided` view on both
sides, one through 256 output elements, and an explicit contiguous F64 seed.
Public metadata, retain, gradients, release and audit recognize the complete
node. Three backward rounds exercise retained and freed graphs; a subsequent
traversal returns the existing freed-graph status.

No-grad scalar fill of a supported contiguous tracked F64 root leaf uses the
existing native mutation path and increments the shared Version exactly once.
Backward detects the real saved-version mismatch before publishing new
gradients. The original client exposes native status 6 as `RuntimeError`,
retaining the underlying `NativeError` in `__context__`. The
[controller correction](../rankn_f64_regression_r41_v1/SELF_MUL_CONTROLLER_CORRECTION.json)
records the complete original client-method identity and both reversible
test edits that align exception checks with this existing public behavior.

## Exact source restoration

The seven release files are `apply.py`, `INPUTS.json`, `CONTRACT.json`,
`functions.json`, `manifest-before.json`, `manifest-after.json`, and
`unit-layout.json.gz.b64`. The entry consumes this static package directly.
Development generators document implementation history; release source
materialization needs only the indexed package and its exact capacity basis.

```sh
python3 -I -S -B tools/current_runtime/rankn_f64_tracked_r41_v1/apply.py \
  --basis /absolute/capacity-source-tree \
  --output /absolute/new-source-tree

python3 -I -S -B tools/current_runtime/rankn_f64_tracked_r41_v1/apply.py \
  --basis /absolute/new-source-tree \
  --output /absolute/new-reversed-tree \
  --reverse
```

Both directions were executed. All 46 source and tool files match their
corresponding complete trees byte for byte. The reader checks complete
function edits, unrelated bodies, aggregate source and unit placement.
The delta changes 44 existing functions and adds 23, producing 3,964 complete
functions in 42 units. The actual ELF contains **32,747 / 32,768** external
calls, leaving 21. The maximum stack path is 403,904 bytes, plus the original
4,096-byte reserve. No compiler or linker limit was raised.

## Evidence and acceptance

[QUALIFICATION.json](QUALIFICATION.json) binds source, image, forward/reverse
reports and each actual population. The [complete v18 archive](evidence/core-v18.tar.xz)
retains all 14,730 original evidence files, with complete member and excluded
rebuildable-product indexes. Every archived member was read back and compared
byte for byte. The original 2,130-case gate retains
2,134 native sessions, 194,354 frames, 206,267 commands and 2,114 saved-wire
replays. All 23 supervised phases completed with clean streams and child
collection. Wire replay checks recorded execution; numerical comparisons
retain separately identified original references or exact arithmetic oracles.

The six reduction cases lift three complete frozen Torch records to ranks
5 and 64. Original inputs and three rounds of gradient bytes are unchanged;
[fixture-recovery.json](../rankn_f64_regression_r41_v1/fixture-recovery.json)
records archive/member identities and exact extraction proof. This is a
reference-derived rank relation, without a new Torch execution.

Historical [v12 qualification](evidence/core-v12-qualification.json), the
[complete v12 archive](evidence/core-v12.tar.gz), and
[development failure evidence](evidence/development-v15.tar.gz) retain earlier
passing and failing populations. Accepted v18 results supersede the four v12
independent-regression failures. The complete PyTorch target continues to use
the [seventeen acceptance gates](../../../compatibility/full-acceptance.json);
general operator, dtype, device and autograd contracts remain ongoing work.
