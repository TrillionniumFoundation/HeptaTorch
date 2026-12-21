# Pinned main optimizer reconciliation

This package compares main commit `d0256238ad1bfcdb74e3a1b572975f4e2e4bc780` with the optimizer3924 SOURCE published at `16dcd48c6f5a58fcfd2dc81f234ea73c3157be76`. It changes no production files. The automatic3924 activation package remains frozen and can proceed independently.

## Findings

| Layer | Fixed main source | Continuation3924 | Integration decision |
|---|---|---|---|
| Public Python optimizer | `bindings/python/heptatorch/optim.py` exports plain F32 rank0–4 SGD. It rejects nonzero momentum/dampening/weight decay, repeated handles and nonempty optimizer state. | Public SGD and AdamW use owned native state, writable state views, configuration updates60201 and state import60202. | Keep the continuation interface; the narrower main object is not its replacement. |
| Selected Adam numerical and protocol bodies | 27 complete functions selected from scalar65/66/67 packages. | 16 are byte-identical; 11 are identical after replacing only fully verified local direct-call forwarders. | No duplicate Adam numerical implementation is needed for these27 functions. |
| Public F64/mixed optimizer state | Lower Adam kernels support F32/F64 and binary64 options. The inspected public main optimizer does not expose that whole capability. | Backend parameter admission, state publication/import and60202 remain F32-only. | Implement typed state admission and lifecycle integration, then qualify a new complete image. |
| Typed SGD options | A separate Half/BFloat16 rank5–64 component has12 new functions and4 changed functions absent/different in3924. | Those specific bodies are not integrated. | Treat as a separate HIA change; preserve captured-error sequencing and decoder codes3/4. |
| Failure order | Plain SGD gathers all groups into one mutation frame. | Owned optimizers execute ordered group frames and retain acknowledged earlier progress. | Preserve each explicit semantic boundary; do not substitute silently. |
| State reads | Plain SGD has configuration-only state. | `state_dict` does not synchronize pending config/state, but membership checks may drain deferred native releases. | Do not describe continuation reads as native-I/O-free. |

## Exact reuse evidence

The result contains every selected Adam before/after body, all projection coordinates and their complete reverse checks. Every permitted local forwarder is read in full, has exactly one call and one return, forwards all arguments in order, and matches the actual exported target's typed ABI and the consuming unit's import ABI. The real target providers are core units02/04/07/14; private same-named copies in rng03 are not used as evidence for imported targets.

The result also contains all16 typed-SGD candidate bodies and the four complete current bodies that differ. Its absence finding uses the entire unique3924 function population reconstructed from all four fixed plan pieces. It does not infer absence from a small source search.

The typed-SGD protocol declares Half/BFloat16, dense contiguous offset-zero tensors of rank5–64. Mode0 retains complete frame rollback. Mode1 records selected optimizer exceptions while preserving specified prior mutations, including the existing momentum-buffer update before a later dampening conversion failure. That behavior cannot be replaced with a blanket atomic transaction or an older decoder that rejects error codes3/4.

## Concrete next public F64/mixed increment

1. Derive an explicitly typed60202 successor. Validate each parameter dtype and each state field separately: moments follow the parameter type; the scalar step follows the pinned noncapturable/nonfused policy. Keep exact shape, no-grad, incarnation, distinct-node, retain-before-release, key/mask and collection rules.
2. Extend the public Backend metadata/publication contract, per-group membership and state views to record dtype and width. Keep one Runtime/Owner and the actual native state identity. Removing only the F32 Python guard is insufficient.
3. Replace the hardcoded F32 non-step load cast with the corresponding parameter dtype through the existing native60018 path. Preserve step dtype policy, staging cleanup, cross-Owner lock order, unknown metadata keys and state alias behavior.
4. Rebind the complete source/64-object image, aggregate, original graph/ABI/stack/ELF limits and public installation profile. The current fixed count is3924 core functions,43728 calls and32638 external calls; the strict external cap remains32768. A changed implementation requires new counts and admission.
5. Adapt the existing full scalar67 mixed/reference regression producers and readers to the exact new source/image. Their current candidate binds a different source/native pair. Test public Module→Parameter→optimizer→state roundtrip, mixed parameter ordering, stale/version failures and cleanup on that new image.

The numerical source comparison is bounded. It covers the selected27 complete functions, ten complete local forwarders and four complete exported targets; it is not a complete recursive call-closure review or a proof of floating-point outcomes. Main's Makefile explicitly leaves its current default at3844 while including separate tracked/detached3924 targets. Equal function counts therefore do not establish source or image identity.

## Replay

Load the unchanged identity helper and Git-blob helper from the exact pins in `input.json`, evaluate `reconcile.js`, and call:

```javascript
await createMainOptimizerReconciliation(U, G)(
  input,
  async function readWhole(pin) { /* return the exact complete UTF-8 SOURCE blob */ },
  async function onCapture(label, raw) { /* preserve complete output before return */ }
);
```

The return is the complete JSON text in `complete-result.json`. The reader needs only the80 explicit SOURCE pins. The four plan pieces are concatenated in ordinal order and fully checked; the logical aggregate is not fetched. The successful assessment performed570 checks, including four explicitly NON_NATIVE projection-rejection controls, over7,650,347 bytes. The result is445,257 bytes and was captured in full before the function returned.

A prior SOURCE reviewer confused private support function names with exported providers and refused; its correction was interrupted by a runtime replacement. The visible failures and unknown boundary are retained. This result belongs to the new explicit SOURCE recovery scope. It does not invent a result for the lost scope.

## Qualification

CPython, HIA compilation, native execution, Torch execution, original logs, original result payloads, CI dispatch and ref mutation were all zero in this assessment. No image qualification is inherited from main, Module3919, another3924 image, or an older regression. No production implementation is changed by this reports-only package.
