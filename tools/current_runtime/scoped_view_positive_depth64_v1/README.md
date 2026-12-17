# Explicit positive-element scoped views through depth 64

This package derives the distinct `scoped_view_positive_depth64_2440` HIA source profile from the sealed canonical-leaf 2,440-function aggregate. It extends the original scoped mixed-view domain to one or more elements and depth 64. It does not change the original typed3104 input population or its expected results.

The source is implemented; compilation and runtime qualification are pending. Public qualification remains **HOLD**. The original failed run 49912204253 remains failed. Its official log reports status 7 instead of 0 at case 2924, `create-view8`; complete saved request/response and preceding Owner recovery is a separate read-only job. This source package does not infer a post-failure Owner.

## Exact parent and candidate

| Source | Bytes | SHA-256 |
| --- | ---: | --- |
| Canonical2440 parent | 7,567,779 | `56eb22d233e4d5da359a7fc218612d0d2d5c78284f4026f5c62b6185897c497e` |
| Positive-depth64 candidate | 7,567,782 | `4218262ea9225cb826701e5bf736248c499c3d7bdab8d1811aa1de465ef6ffb8` |

The complete parent is `reports/public_leaf_canonical_handle_v1/candidate2440.hepta`, Git blob `cd1e5b0c7eeb20320f4de667b7eff3bb64cac7bc`. The complete candidate is `reports/scoped_view_positive_depth64_v1/candidate2440.hepta`.

## Five explicit HIA changes

| Complete function | Original boundary | New boundary |
| --- | --- | --- |
| `cross217220_view_meta` | Valid metadata depth at most 8 | At most 64 |
| `cross217220_attach217` | Valid parent depth below 8 | Below 64 |
| `cross217220_create220` | Valid parent depth below 8 | Below 64 |
| `cross217220_canonical` | Element count greater than 1 | At least 1 |
| `cross217220_gradient_canonical` | Element count greater than 1 | At least 1 |

Each function has one recorded local edit and one whole-function replacement. All other 2,435 complete functions are byte-identical. The entire function order, all function and block parameter lists, SSA declarations, call sequences, error paths and transaction implementation remain identical. The complete 225-node callee closure and 500-node reverse caller closure are recorded, including the five changed functions; the other 220 callee bodies remain unchanged.

The new domain retains Half/BFloat16 (codes 5/6), ranks 5–64, positive canonical strides, exact descriptor counts, maximum 262,144 elements, immediate-parent containment, shared-storage/Version/incarnation checks, ultimate leaf offset zero and exact two-byte-per-element root storage. Empty scoped views still refuse. Existing legacy 218 depth 8 and legacy 221 depth 64 boundaries remain unchanged.

The gradient predicate changes with the source predicate so a one-element public gradient has the same explicit positive-count domain as its source. No numeric arithmetic, rounding, accumulation, public leaf registration, Owner layout/header/slots, allocation protocol, wire format, command version or response rewriting is introduced.

## Why the complete population matters

An input-only JavaScript geometry projection of the frozen `tests/typed_triangle60011_v2/cases.py` loops includes all 3,104 recipes, 194 sessions, 24,832 backward calls and 49,664 lifetime phases. It identifies eight deep mixed rows (2924–2927 and 2972–2975), with 320 edges beyond the old depth limit, and two one-element mixed rows (2977 and 2997). Every original recipe and assertion remains required. This projection is static source analysis, not actual PyTorch or native evidence.

The original bounded mixed-view profile deliberately refused depth 9. Those original 88 cases and their depth-9 refusals must remain tested on the unchanged parent profile. Their refusal expectation is explicitly superseded for this distinct successor; it is not silently relabeled as a passing successor test. New runtime controls must exercise accepted depth 64 and rejected depth 65, one-element actual reference-backed views/gradients, empty refusal, both scoped creator paths, same-frame rollback and the untouched legacy-218 bound.

## Source constructor

```sh
python3.12 -I -S -B tools/current_runtime/scoped_view_positive_depth64_v1/compose.py \
  --parent 2440 \
  --source reports/public_leaf_canonical_handle_v1/candidate2440.hepta \
  --output /absolute/fresh/scoped-positive64-source
```

The output directory must be new. It receives complete `parent.hepta`, `aggregate.hepta`, `source-admission.json`, and copies of the three physical constructor inputs in `producer/`.

The constructor authenticates all parent/candidate bytes, all five complete replacement bodies, local and whole forward/recorded-position/global inverses, the complete untouched-body census, every original direct call edge, the full callee and reverse-caller closures, and the retained legacy-218 body. Its result is `SOURCE_ONLY_SCOPED_POSITIVE_DEPTH64_DERIVED`, never a native PASS. The separate `constructor-edits.json` contains the whole original Python source and its seven complete derivation edits for independent source checking.

## Static partition result and runtime boundary

Replaying the complete original partition/source-envelope rules in JavaScript gives 44 units for both sources, identical memberships and order, 104,748 instructions and 25,625 blocks. Maximum function arity is 12; maximum block arity is 16. The largest generated unit has 3,598 instructions, 991 blocks and 271,115 source bytes. Exactly three code units change their source bytes; both support modules are identical. No compiler/linker limit is relaxed.

Actual qualification still requires fresh two-cold builds, exact same-byte source/image admission, the full original 3,104-case native and independent replay routes, the original private reference/custody, all original negative and resource predicates, parent-scope regression and the new explicit boundary controls. No earlier image's result qualifies this candidate.

The author review records source identities, complete inverses, boundary analysis and the reproducible static JavaScript partition/projection code. No Python, compiler, native program or Torch was executed while authoring this source package.
