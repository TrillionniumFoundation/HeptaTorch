# Native complex32 storage and fill, r47 v1

This successor adds a four-byte complex32 storage dtype to current96 HIA. It
also repairs no-gradient high-rank integer storage admission and an audit
predicate that reported an unrelated normalization error for high-rank objects.
It does not qualify a complete PyTorch implementation.

Compose this package with `current96_live_dtype_audit_r47_v1`, which repairs the
independent global dtype audit ceiling. All seven changes here are complete HIA
function replacements. `native_before` contains exact inverses; `SPEC.json`
binds both sides by SHA-256. Frozen packages, native function/import sets, and
all original resource limits remain intact.

## Native changes

| Function | Change |
| --- | --- |
| `dtype_width` | Admit previously unused public code 13 with width 4. |
| `typed_from_wire` | Admit code 13; retain reserved code 3 rejection and existing constructor checks. |
| `rankn_views_geometry_valid` | Recognize code 13 in the complete geometry/storage validator. |
| `rankn_fill_word_valid` | Admit one 32-bit complex32 word; reject words beyond four bytes. |
| `rankn_fill_tensor` | Route code 13 through existing no-gradient storage/root validation, preflight, write, and one version bump. |
| `rankn_create_from_wire` | Use the existing dtype-width domain plus explicit code 3 rejection, retaining every rank, extent, storage, alias, and lifetime check. |
| `f64history_audit_v1` | Probe normalization inside its existing dtype 0/4, rank 0..4 domain; every other live node uses the unchanged original fallback. |

The audit change prevents the normalization predicate's `valid()` call from
setting status 7 on an unrelated high-rank object before its own dtype/rank
check. Invalid/non-live inputs still enter the original body. The original
normalization body, fallback geometry validator, and graph validator remain
byte-for-byte present. The change does not mark a tensor valid by itself or
skip the outer ownership audit's traversal.

On the live-dtype predecessor, the result has 4,415 HIA functions, 44,832 blocks,
210,343 instructions, and the original 64 compilation units. Source SHA-256:
`4f4469e3090391b9eb3df403366232ef84ccd31437b1f824a59fe77e97fdb75f`.
The fresh native build is 16,457,728 bytes, SHA-256:
`1dc617de03c2b59633a72573c28fe8745c644a13ae7816f8c1e9769d47f9930d`.

## Client transport and boundaries

Both fixed 14-file clients expose `complex32` and `chalf`. Creation, literal
import, `full`, `fill_`, metadata, `to_bytes`, `tolist`, and `item` recognize the
dtype. Production code never uses Python's binary16 packer for target conversion:
both components go through existing native command 204. Real scalars retain
their integer/bool/real source kind so existing scalar-range checks still apply.

The existing no-gradient command 147 alias path serves dtype 9..13 as well as its
original bool/int64 dtypes. It retains Storage/Version ownership and complete
geometry checks without admitting these types to numerical index-selection
kernels or autograd. Composing the separate iteration client successor closes
the integer rank 5/rank 6 creation/alias gaps.

Complex32 arithmetic, autograd, component views, and conjugation are outside this
increment. `.real`, `.imag`, and `conj_physical` explicitly raise
`NotImplementedError`. High-rank aliases are qualified for bytes, shape, strides,
shared Storage/Version, writes, and lifetime; complete PyTorch view-base
semantics are not claimed.

## Reproduce

From the repository root, after assembling the verified live-dtype predecessor:

```bash
python -I -S -B tools/current_runtime/current96_complex32_storage_r47_v1/apply.py \
  --base-assembly build/current96-live-dtype --output build/current96-complex32

python -I -S -B build/current96-complex32/source82/tools/current_runtime/build.py \
  --source-root build/current96-complex32/source82/tools/current_runtime/source \
  --manifest build/current96-complex32/source82/tools/current_runtime/source/manifest.json \
  --compiler build/toolchain-r47/stack-module-compiler \
  --linker build/toolchain-r47/stack-linker-session \
  --output build/current96-complex32/native

python -I -S -B tests/current96_complex32_storage_r47_v1/run.py \
  --assembly build/current96-complex32 --reference-assembly build/current96-mish \
  --native build/current96-complex32/native/heptatorch \
  --baseline-native build/development/cold/heptatorch \
  --client-kind matching --output build/current96-complex32-test-matching
```

Run the last command again with `--client-kind canonical` and a fresh output
directory. All outputs must be new. Assembly verifies complete tree membership
and input identities before writing. Use `-B` for source imports so bytecode
files do not invalidate exact membership.

## Test contract

The runner pins and replays the retained actual-Torch 680-fill report,
`r0000_REPORT.json`, SHA-256
`d90d69d0c3a08d2fd37f022542772613eae460527e574b696e0536fdb4ccf035`.
It preserves original order, exact initial/result bytes, public dtype identity,
geometry, one version increment, and stable Storage/Version identity. Its bounded
expectation is 520 matching cases: previous 480 plus 40 complex32. The four float8
dtypes remain 160 explicit unexecuted gaps, so the original complete 680-case test
still does not pass.

Additional checks cover 81 fills over scalar, empty, and rank 1..64 shapes;
binary16 ties, subnormals, signed zero, infinities, and NaNs; alias lifetimes;
eleven refusals; live/final audits; and deterministic full owner-byte replay.
Native refusals preserve the owner pointer and every owner byte. A Python
`NotImplementedError` after a successful canonical metadata transaction can
exchange equal owner buffers; every owner byte and public tensor state must
still be unchanged.

The matching client additionally compares an existing mixed F32/F64 softmax
graph, exact gradient bytes, and live audits to the original Mish image.
Canonical has no public softmax surface, and its report records that limitation.
No new Torch/NumPy execution is claimed. The stdlib half encoder appears only
in the test oracle. Finite out-of-range half-conversion semantics are not newly
qualified by the component cases.

## Retained results

`tests/current96_complex32_storage_r47_v1/evidence/RESULTS.json` records the
completed bounded qualification. Both clients passed all 520 representable
retained cases, 81 additional fills, 3 alias lifecycles, and 11 refusal cases. Each
captured and replayed 111 complete owner states and ended with only descriptor
pages retained. Matching replayed 16,505 frames; canonical replayed 10,015.

The separate integer iteration regression passed 44/44, including all eight
previously failing rank 5/rank 6 cases. Its precise client basis is recorded; the
later client correction changes only complex32 source-scalar preservation.

`ARCHIVES.json` indexes every retained file with size/SHA-256. The archives
contain the complete matching/canonical result and wire/owner evidence, the
iteration evidence, and every native cold-build artifact. Every archive member
was decompressed and compared to its original bytes before the evidence was
recorded. `STATIC_REVIEW.json` confirms that restoring the seven function
inverses reproduces the entire parent runtime byte-for-byte.
