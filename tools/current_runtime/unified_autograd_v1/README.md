# Unified native autograd, isolated session families

**Experimental composition with a read-only selection fix.** The original
version incorrectly persisted a temporary family selector after an empty
gradient query. The corrected 2166 source and its 2185 layout successor were
cold built. The latter passed all 24 retained frozen refusals plus eight IEEE
migrations, twelve branching cases and 44 native cases against recorded Torch.
Exact current identities and scoped results are in
`selection-fix-validation.json`; this does not claim a fresh Torch execution.

This package combines fixed2071 and fixed2077 while preserving every complete
parent source. It provides native gateways for two session families:

| Family | Opcodes | Included implementation |
| --- | --- | --- |
| 2077 | 168, 217, 218 | Transpose-copy, typed view backward, retained view chains and same-leaf Add |
| 2071 IEEE | 220, 221 | Typed leaf/chain backward with all Half/BFloat16 raw16 seed values |
| Unselected | Existing neutral opcodes | Common 2019 shared function bodies |

A successful backward, Tensor/view creation, nonempty gradient publication or
object release selects a family after the entire frame succeeds. Empty get,
metadata/value reads and unselected clear preserve the prior selector; clear
creates no family-specific state. An established Owner retains that family across neutral requests and
after releasing its tensors. A frame containing both families, or a request
from the other family in an established session, is refused with status 7.
Use separate native sessions for the two families. Cross-family graphs,
shared gradients, and transfer of raw serialized parent Owner states are not
supported by this version. Each parent's geometry and graph restrictions remain.

## Reconstruct and build

The full original input identities are mandatory:

| Parent | SHA-256 |
| --- | --- |
| 2019 | `0fe1797f90f92ea68f64faf1b635b0972cf518cc8cb9cf1981cb370df2fb4eb6` |
| 2071 | `0056e0583ec9ab91bf9eed9d016abb2fbeee5d3df357bbf34bc4668655f4015f` |
| 2077 | `faa0fb25d0625c6fd839c2a434516bc1d6817e942b6d0a8a3e6eb138340d98c8` |

The 2071 source is produced by `autograd_v1/build.py`; the 2077 source is
produced by `typed_chain2077_recovery_v1/build.py`. The complete authored HIA
gateways are checked in. Composition requires their bytes to equal
`emit.build()` exactly, without regenerating or modifying repository files.

```sh
python3 -I -S -B tools/current_runtime/unified_autograd_v1/compose.py \
  --source2019 /absolute/path/source2019.hepta \
  --source2071 /absolute/path/source2071.hepta \
  --source2077 /absolute/path/source2077.hepta \
  --output /new/output/unified

python3 -I -S -B tools/current_runtime/integrated_is_set_to1317_v1/partition_portable.py \
  --runtime /new/output/unified/aggregate.hepta \
  --rng tools/current_runtime/integrated_is_set_to1317_v1/rng03.hepta \
  --owners tools/current_runtime/integrated_is_set_to1317_v1/owners.hepta \
  --name unified-autograd2166-v1 --prefix hiaunified_ad \
  --output /new/output/unified/source

python3 -I -S -B tools/current_runtime/linker_input32_v1/portable.py \
  --manifest /new/output/unified/source/manifest.json \
  --source-root /new/output/unified/source \
  --compiler /absolute/path/stack-module-compiler \
  --linker /absolute/path/generator-session-linker32 \
  --output /new/output/unified/native
```

The native compiler SHA-256 is
`b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f`;
the linker SHA-256 is
`8f3da261f5ef3924460897031a23ed1eb4d69cac9537e8da87a6cea738cf4417`.
Python constructs and validates HIA source. The resulting application executes
as a native ELF.

## Composition boundaries

Each parent changes nine common2019 functions. The two changed-name sets
overlap only at `command`, `tensor_row_release`, and
`u1542_rankn_adview_base_valid`. Their 52 and 58 added functions have disjoint
names and remain byte-identical in the new source.

All 15 affected shared functions receive native family gateways. Thirty-five
complete aliases preserve the common and changed bodies, including the common
entry and state header. A gateway calls exactly one historical body; it does
not combine two validators' acceptance results. This keeps the 2071 ordered
release fix and gradient binding checks separate from the 2077 layout and
gradient checks. Whole-source inverses recover all three fixed parent
aggregates byte for byte, with original function order and headers.

The new family selector uses control word 4088. The fixed input sources and
external Owner/RNG sources have no direct use of that word; their whole-file
SHA checks prevent silent changes to those inputs. Original initialization
zeros the entire state and original state migration copies the complete control
prefix, preserving the selector.

The unchanged `frame_valid` bounds the record count by the actual input and
the 1 MiB frame limit before the gateway scans the record array. The scan is
read-only. Entry receives the Owner module's newly allocated trial buffer,
writes a temporary `256 | family` selector to that trial. A successful original
command may add temporary bit 512 for a state-introducing/release operation.
After full-frame success, entry commits the family only if that bit was set;
otherwise it restores the prior selector. Both temporary bits are removed.
Empty gradient queries and no-op clears therefore preserve every Owner byte
and leave an unselected session at zero. A failed family frame leaves
the trial pending. Ordinary refusal drops that trial and returns the original
Owner. The new state-header wrapper retains every original check and admits
only committed selectors 0, 217 and 220.

The older targeted-gradient semantic-error commit path is restricted to its
separate single opcode-142 request. Neutral frames retain that old contract;
that request cannot also contain a family opcode. These routing and transaction
boundaries require their new dedicated native regression before being treated
as qualified behavior.

## Current fixed identities

The corrected 2166 source SHA-256 is
`2c2c6b157ecda6a5e051792fc69e6e5d62b96bbea7ea7344524eb308a1a3480e`;
its 39-unit ELF SHA-256 is
`94f136bdb2169b62d700deaed3bef6fda6acc04d93bdc075efeed37e3bec88f6`.
The corrected 2185 layout successor source SHA-256 is
`3eb8a7b254aa07e941f01c839e4f96fcc45907ef968fb69bd4b68b2d5b8227c0`;
its 40-unit ELF SHA-256 is
`64cb3046131ba3bcf62d4493d570c747fa836c3dfaef99ca8144a0b58c79d6c6`.
`selection-fix-validation.json` binds the actual builds and scoped tests.

## Earlier observations on the superseded source

The local build and regressions completed before the execution environment
went offline:

| Check | Observed result |
| --- | --- |
| Whole 2019/2071/2077 source inverses | All byte-identical |
| Complete source | 6,773,478 bytes, 2166 functions |
| Source SHA-256 | `0963269a41c157049db9e834388b0923168bb268f20ffde23b5de195d736285e` |
| Cold compilation | 39 native units, 40 compiler/linker processes |
| Native ELF | 8,278,016 bytes |
| ELF SHA-256 | `3cb3caa28ed7941cceef528e494bde508df1726bca38ad50c0675a5b31c7ed7b` |
| Branching regression | 12 cases, 84 backward calls, 108 complete Owner rollbacks: PASS |
| IEEE regression | 52 cases, 208 backward calls: PASS |
| New actual PyTorch reference | Not executed |
| Recorded-reference 2077 native regression on this ELF | Later executed: 44 children PASS; no fresh Torch |
| Empty-query read-only selection contract | Later failed; corrected source identities are above |

IEEE coverage includes all 65,536 raw16 values for both dtypes and both
backward opcodes. The existing native regressions compare arithmetic and
ownership independently; their success does not transfer historical ancestor
qualification.

```sh
python3 -I -S -B tests/typed_backward_branching_v1/run.py \
  --binary /new/output/unified/native/heptatorch \
  --output /new/output/branching --repository /absolute/path/HeptaTorch
python3 -I -S -B tests/typed_backward_ieee_v1/run.py \
  --binary /new/output/unified/native/heptatorch --output /new/output/ieee
```

`local-observation.json` preserves the earlier observation. Those arithmetic
and ownership subset successes did not establish the empty-query contract.
The current complete `gateways.hepta` has 20,427 bytes and SHA-256
`e6e679044d2f123cb79e68c9e3e7a94c02828e71f4262f27a0ca4852333d540c`.
The original 25 test sources and full recorded Torch fixture are reused by
`tests/unified_autograd_recorded_v1`; the dedicated isolation gate also checks
empty get/clear neutrality and failed/mixed transactions. Full finite, fresh
Torch, layout and wider runtime gates must bind the same actual executable
before combining their results into a broader claim.

## Independent full-private-reference guarded2191 qualification

A fresh cold build of the exact guarded2191 source and7e9d7b59 native image passes the original284-case regression and all64 fresh actual-Torch cases. The reference interpreter, support files and all12,567 immutable wheel members are independently checked; all17,482 installed files remain byte- and mode-identical before and after. The complete7,255-file raw archive and process/publisher records have been pushed.

See [the complete build and348-case report](../../../reports/unified2191_autograd348_v1/README.md). The original local reports retain their original scope fields. The new report adds an independent complete private-installation execution and does not claim that the earlier collector performed that custody check. Cross-family autograd, full PyTorch contracts and other gate populations retain their separate status.

## Fresh Torch30, native44 and layout/autograd6 on guarded2191

The same cold-built `7e9d7b59…` image now passes all44 native cases against a newly executed30-case Torch reference, plus all6 layout/autograd interleaving cases. The independent supervisor checks all17,482 private installation files before and after; the original collector's narrower custody fields remain unchanged. All2,480 original files and40 publication streams are preserved. See [the complete qualification](../../../reports/unified2191_fresh44_mixed6_v1/README.md). This finite result does not qualify cross-family autograd or the separate full-layout population.
