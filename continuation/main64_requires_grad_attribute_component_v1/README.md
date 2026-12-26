# Current4403 ordinary requires_grad attribute SOURCE component

This is a source candidate only. It does not change any existing production input,
workflow, fixed252 control, SOURCE artifact, HIA file, or native image.

## Exact source change

The current 127897-byte Tensor client is preserved at
`before/client/heptatorch/_tensor.py`. The only edit inserts the complete existing
1584-byte main setter/deleter immediately after the one requires_grad getter.
The new client is 129481 bytes. Removing that exact insertion restores the complete
original identity. All other thirteen clients are byte-identical; the prepared
`after/client/heptatorch` package has fourteen files and 352637 bytes.

The donor main client is provenance, not a replacement client. The original
TRANSFORM.py and INDEPENDENT_VERIFIER.py are copied without any code change.
The current branch did not contain the donor package at fixed commit
cc4d34f1bd6ccc2b8640f52ff2e265412bc2441f; necessary main originals are carried under `donor/`.
The complete derivation identifies every original and new file.

## Existing interface and scope

The new ordinary F32 rank-0-through-4 property uses the existing metadata getter,
public is_leaf refresh, requires_grad_ method, command90, and session RLock.
All those original method bodies remain unchanged. Non-bool values and deletion
raise the original requires_grad RuntimeError. Nonleaf True and False assignments
retain their different original error messages. Existing bool/int64 True refusal
and False route are preserved; no dtype is created. The literal donor guard value9
has no current DType member and does not enable uint8. F64, complex and high-rank
attribute assignment remain outside this candidate.

No HIA payload was modified or reread as a new admission. Original census and
fourteen limits are inherited from the fixed complete materializer input and
remain metadata, not a new SOURCE or native result.

## Prepared static source check — NOT EXECUTED

The future source-only command is:

```text
<approved-cpython3.12> -I -S -B continuation/main64_requires_grad_attribute_component_v1/static/verify_current_source.py
  --repository-root <complete-checkout>
  --input continuation/main64_requires_grad_attribute_component_v1/static/input.json
  --input-sha256 5eecb39f8b95c3f455caf387845e991efd5a6c7bebcb1d7ffb7029e9f562cf9f
  --output <fresh-directory-outside-checkout>
```

The adapter independently reads the before and after client files, checks its exact
41-file/1236030-byte roster and all identities, compiles client source without
importing it, and invokes only the original text transform/inverse and AST verifier.
The input itself is a separate 17475-byte pinned file. It forbids process, network
and native execution and refuses optimized Python, which would disable the
original source assertions. Success writes one complete REPORT.json and a compact
pointer; any exception propagates as a nonzero exit. The report's SOURCE/cold/native/
numerical qualification fields remain false. No Python or syntax checker was run
while authoring this package.

## Original thirteen native cases — UNBOUND

`native-regression/regression_real_native.py` is the complete unchanged original
6042-byte script. Its adjacent CLIENT14_MANIFEST.json now binds this exact current
fourteen-file candidate. The original frozen4410 manifest is kept only as a
before-image; nine records change and five already-identical records remain.

The original script requires --client-root, --binary, --binary-sha256 and --output.
The new preparation input leaves all actual SOURCE, cold, image, client-root and
native-result bindings null. No runtime supervisor or budget authority is invented.
Only a later approved matching image/client binding may run the existing thirteen
cases. This package does not run Torch, a native program, or the original controller.

## Integration is a separate step

The current SOURCE13 Tensor copy has the same original8b680a identity. A later
explicit SOURCE successor must propagate this one Python copy and rebuild the
relevant CLIENT_INPUTS/manifest/producer bindings while retaining historical
domains. This package deliberately creates no production source input and changes
none of the currently running or already frozen chains. Root owns publication and
any future execution. Source review does not transfer an old PASS.
