# Typed seeded view VJP166: isolated1555 read-only lookup successor

This candidate implements an explicit seeded, single-edge VJP for a bounded
Half/BF16 differentiable-view domain. It is an independent operation, not an
extension claim for the existing full autograd engine or `.grad` accumulation.
No remote SOURCE, compiler, native or Torch execution has occurred for1555.

## Complete source and exact change

The complete1555 aggregate is5,095,294 bytes, SHA256
`44145f8cca9d538aaa0c6772f94e184d564df6d45a0370a8ba3dbcd2b69b2a82`,
actual Git`2266f170119869ce4e92df3c1c64c57b06e6a74f`.
The prior1554 aggregate remains the original5,094,534-byte`996d8cc4...` source;
the original1542 aggregate remains5,062,247-byte`329fe048...`.
Both complete inverses are executable in`compose_readonly_lookup.py` and their
full endpoints are retained in`source-v3/whole-derivation.json`.

Only two call-site names change in the old VJP command. The new
`rankn_typed_view_vjp_lookup` copies the entire original
`rankn_adview_lookup`, with its function name changed and its one refresh call
replaced by the original`rankn_adview_public_state_valid` call. All1,553 other
1554 functions remain byte-identical. Relative to1542, the public command
wrapper is the same wrapper already introduced by1554; all1,541 other parent
functions and their order remain exact. There are13 appended VJP functions.

The numerical data-path closure remains72 functions. The separate complete
delegation closure, including legacy command paths, contains1,302 functions.
Neither count is presented as the other closure.

## Why a separate lookup is necessary

The1542 refresh behavior is intentional. Its view validity predicate accepts
cached view Version less than or equal to the live shared Version. A successful
refresh then stores the live Version in the view descriptor at byte656. A real
no_grad mutation of the base can therefore leave a valid view whose cached
Version is0 and shared live Version is1.

VJP166 promises to preserve every input descriptor/Storage/Version/geometry
field. Calling the refreshing lookup violated that stronger operation promise.
The original24 local records all used initial live Version0, so they did not
exercise this boundary. Their complete bytes and finite results remain1554
history; they are not relabeled as1555 executions.

The new lookup retains the entire prior live-handle and public-state validation.
It omits only the successful view cache write. Invalid public state still
produces the original status9. The old refresh and lookup each called
`terror(9)` on that failure path; the new lookup calls it once. The full frozen
`terror` body writes only when the current error is0 and always returns0, so
the old second call is idempotent. An earlier invalid-handle result remains the
unchanged earlier lookup result, which can report status1. Valid base and view
returns remain their exact node identities. The helper's declared
read/write/trap effects are unchanged because original error recording remains.

`source-v3/lookup-return-map.json` contains the full original functions and
complete new helper, not a summary-only error-map assertion.

## Operation boundary remains unchanged

The command is`[166,1,1,view,base,seed,0,0]`. The base and direct op44 view have
rank5 through64, Half or BF16 dtype, and a strict enabled leaf base. The base is
nonempty C-contiguous when size-one strides are ignored, with at most262,144
elements. Each relevant storage is bounded by524,288 bytes. Nonzero byte
offsets are supported when their complete range checks pass.

The view uses a conservative positive-stride, injective geometry entirely
inside the visible base. The seed has the view shape and dtype, its own checked
read geometry, and Storage and Version independent from the base. Repeated
seed reads are allowed; overlapping destinations, multi-edge accumulation,
empty views, non-C bases and seed aliases remain outside this first domain.

Every destination index is relative to the visible base storage offset. A
fresh full-base-shape C output is initialized to zero, then the selected seed
raw16-bit words are copied into distinct destination elements. The output is
noAD, has independent Storage/Version, zero offset and initial Version0.
No input `.grad` state or graph is consumed or updated. Failure cleanup uses
the unchanged public Owner transaction; direct-entry cleanup and OOM behavior
have not been qualified.

The mathematical reference remains
`torch.autograd.grad(view, base, seed, retain_graph=True, create_graph=False, allow_unused=False)`.
The exported result convention remains a detached contiguous clone of that
gradient. The unexecuted reference observer records both the raw gradient and
the normalized clone, including all17 fields. It does not assume that their
metadata agree. The fixed24 recipes, observer, upstream sources and UNBOUND
contract are unchanged; `REFERENCE_READY=False` remains a fail-closed gate.

## Actual local checks of1555

The exact unchanged source parser and partitioner completed locally:
1,555 functions,19,003 blocks,71,570 instructions and30 complete units.
The local type/SSA checker checked all14 functions added or changed relative
to1542. The checker changes are only exact census and candidate-name updates;
their complete forward/inverse endpoints are retained. These are local source
checks, not a remote SOURCE gate or native compile.

One focused version-change recipe uses original case0's rank5 Half geometry
and exact raw seed. Both full1554 and full1555 programs execute the original
Owner model and a real wire163 no_grad base fill. The fill changes the shared
Version0 to1 while the view cache remains0. The1554 execution then reproduces
the cache write;1555 preserves all three complete input witnesses. No HIA
helper is substituted.

The1555 helper is also called for both live handles immediately before the
VJP. Those two calls preserve the complete1,223,312-byte Owner state.
The successful VJP necessarily allocates a new output, so its whole Owner is
not claimed to be unchanged. Instead, all input fields are checked unchanged,
and both programs' complete post-VJP Owners are compared. Their only byte
difference is the old cache write at Owner byte177,552. All output17 fields,
complete output identity records, command/reply frames, four release frames,
original audits and final retirement checks agree. The numerical output also
equals the previously executed zero-Version case0 output.

Eight complete Owner states total9,786,496 bytes. They are retained losslessly
in the external transport carrier as individually hashed compressed originals.
The independent read-only checker reconstructs the original descriptor/arena
addresses from the frozen layout, binds20 full witnesses and2,160 words plus
all storage/geometry bytes, and verifies the one-byte state difference. It
does not execute HIA, Torch or a Tensor operation. The new actual evidence is
limited to this boundary; the original1554 full24 remains separately scoped.

## Reproduction inputs and pending work

All new source, generator, full function inverses, validation scripts, actual
local SDK records and complete local reports are included in the review.
`receive_owner_originals.py` restores only the eight complete Owner artifacts
into a fresh local directory, verifying compressed and raw identities.
`verify_readonly_lookup_records.py` takes the actual-record directory, the
original case0 JSON and a fresh output report path. No remote request is frozen.

The reference observer, custody binding, remote SOURCE/negative controls,
own compilation, native comparison and independent replay still require their
own complete source and exact request reviews. No1524/1542/1554 qualification
is transferred to1555, and no default entry or repository ref is changed here.
