# State-copy local-call capacity successor

This is an independent SOURCE candidate based on the immutable state-copy package published at
`4c5c9eedd21e52b55906c6ba8a701fdfe112e7bf`. It does not modify that package's 29 files.

## Concrete source change

The complete unit60 changes 213 call-target tokens in 49 existing function bodies:
getw 70, getr 49, putw 74 and reply_error 20. The existing state_copy60200_getw/getr
forwarders are reused without editing their bodies. Two typed local forwarders for putw
and reply_error are added. Each forwards every original argument in order and returns
the original result unchanged, with the identical complete effect signature.

The source contains two additional real call instructions. External relocation sites
fall by 211, from 32,756 to 32,545. The original Owner/probe qualification variant falls
from 32,763 to 32,552. All calls total 43,649 for the core and 43,657 for the probe variant.
The strict external-call gate remains less than 32,768, allowing respectively 222 and
215 additional entries before rejection. This is added capacity, not full PyTorch closure.

All 64 objects remain. Unit60 has 59 definitions, 133 signatures, 462 blocks and 1,994
instructions. Its whole source is 177,036 bytes. The other 63 complete units are unchanged.
The complete core has 3,919 definitions. The new aggregate is 12,858,143 bytes with SHA-256
`e4c9cbbb93e5f7bc1762e172d36a2e1fa8e4c7a305048b9bc28bbec17dff247c`.

## Source and execution boundaries

The original 65-function/1,000-block/3,600-instruction packing checks are unchanged here.
The real compiler bounds of 256 signatures, 2,560 blocks, 8,192 instructions and 1 MiB
source/object per unit remain unchanged, along with 64 objects and the original stack
budgets. The separately pinned image16 tool profiles remain explicit; this change does not
reclassify an old 8 MiB tool or the HIACGS01 launcher as the HIASTKR1 owned-entry runtime.

Each executed changed site adds one ordinary local call and return around the same
provider. Complete original provider bodies and the module dependency graph show that
these providers cannot re-enter unit60, so the source-level increase is at most one active
local forwarding frame. Exact machine-stack bytes, object bytes, ELF relocations and
resource costs must be measured on the new image. No speedup is claimed.

The Python transformer reconstructs both the complete unit and complete aggregate and
verifies whole-byte inverses. The original builder, import/ABI checks, module DAG,
packing checks and probe composer are reapplied to the emitted sources. Full before/after
sources and all transformed sites are recorded. The 49 changed existing bodies are not
described as byte-unchanged.

## Preserved behavior and required native gates

Opcode60200, the explicit no-grad requirement, same shape/dtype restriction, six raw-word
dtype widths, rank0..4, signed-zero preservation, overlap/address checks, requires_grad,
Storage/capability preservation and shared Version increment are unchanged. Self-copy
and zero-numel success still increment Version. Ordinary Owner rollback and the separate
retained/Saved semantic error-commit rules retain their original meaning.

All 55 native cases on each cold image, the original 17 owned-entry capacity/overflow/
bounds/late-error processes, the two seed sessions, the pinned 41-case Torch reference
and all 82 exact cross-execution comparisons are retained. The source package also runs
the original adapter and fixture controls and adds one complete transformer positive and
five specific refusals for argument order, return value, buffer ABI, the reused getw
shim and repeat application. These are SOURCE controls, not native behavior results.

The build gate requires a candidate-specific local-forwarders SOURCE qualification.
Its fresh cold build checks the actual 64-object relocation population of 32,545.
The original probe preparation checks 32,552. Both require the original complete machine
stack inspection. No parent image or qualification is inherited.

## SOURCE entry

The independent workflow uses pinned checkout and upload actions, isolated CPython3.12
and the complete 117-file source lock. It compiles Python before importing the checker,
retains all source results and failures, and does not invoke the native gate.

```sh
python3.12 -I -S -B tools/current_runtime/main3908_state_copy_local_calls_v1/check_source.py \
  --contract-sha256 a71d6703657a8271fabbafff0151dd0973f600b57d8c13001f527df77cc840b4 \
  --output /absolute/fresh/source-output
```

The separately callable native gate is intentionally disabled. Actual activation requires
a new complete SOURCE receipt and explicit contract update, followed by fresh compiler/
linker, ELF, stack, Owner, behavior and reference execution. SOURCE construction and static
call counts never imply that those runs occurred.

## Remaining product scope

General Tensor.copy_, dtype casting, broadcast copying, buffered overlap handling,
cross-session transfer and implicit global no-grad are outside this primitive.
Pinned main Module/Parameter sources remain provenance; integrating that public surface
and load_state_dict into the continuation is separate work. A future packing strategy
can be reviewed against true compiler limits, but no packing limit is raised here.
