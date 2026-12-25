# Bound NLL source-only capture reader: run 51854646639

This is the first binding of the new source-control reader to a real job.
It has not been invoked.

## Fixed target

- Repository: TrillionniumFoundation/HeptaTorch
- Ref: refs/heads/hia/continuation-20261215
- Run: 51854646639, attempt 1
- Job: 160315310151, source-control-extraction
- Activation head: cd4adaa41fc2beef457808b97828b4003c0c4d51
- Workflow: .github/workflows/hia-nll252-control-source-extraction.yml
- Workflow blob: 0ba0609863773de62f279e6b30009f07be2e1741

The complete root registered-target is fixed by
`cf65a0d909cdb466e2e186299df4c74d26ced14f` / 20099 B /
`311d8a609eb8cae42236cfe5ee59da22e8db5d77246ca4f27e4836fa861a0160`.

The only accepted capture path is:

`continuation/actual_nll252_control_source_readback_v1/actual-run51854646639-job160315310151/capture/cd4adaa41fc2beef457808b97828b4003c0c4d51/160315310151/capture.json`

No capture is supplied in this package. Input.capture is null. The previous
run 51853250360 had no job and is explicitly excluded. It is not a source for
this reader and is never queried or replayed.

## Actual entry contract

```js
const result = await Function(entryRaw)()(IO, H, rootCapturePin);
```

The new entry has exactly three arguments. Root must verify its complete entry
identity before calling it and supply the registered new completed capture.

The entry fully reads and checks its fixed reader, input, registered target and
exact-number codec. It checks all nine target fields, six capture-specification
fields, original whole run/job identities, workflow/package pins and registration
pre-capture flags. It then invokes the unchanged new reader once.

The queued status in registered-target is an immutable historical registration.
It does not claim that the job remains queued at read time. The later capture
must independently say the exact registered job completed and was captured once.

## Preserved reader contract

The reader remains `aad3458546b7e555ca5a5c4e43c8cfba58254b80`; no function changed during binding.
All 12 roles, original 2 MiB member bound, source-only 8 MiB packet bound,
62-input custody, 56 shard receipts, three full stream receipts and source-only
nonqualification conditions remain unchanged.

Seven complete source returns plus four diagnostics and TRANSPORT are required
for source-only completion. Zero packets, absent TRANSPORT or a valid COMPLETE
group ending at EOF before its final PART produce INCOMPLETE. Malformed JSON,
unknown framing, conflicting roles or a new group before the prior group
finishes are integrity errors. No missing content is synthesized.

Four controls remain original bytes. No worker, comparator, qualifier, native
program, Python, Torch or source gate is run by this reader.

## Validation and pending work

The new input has eight complete top-level field changes from the unbound
template; forward and inverse entire bytes agree. Author performed
51 direct static checks and syntax compilation only.
The new entry/factory/read method and all old CLOSED entries have zero author
calls. No actual capture, log or artifact has been read.

Held's template peer `8c4a0867c48b81317447b951bb54b205c04f413a` covers the unchanged reader and
unbound template. Its scope does not automatically cover this new binding.
A limited binding addendum is requested. No old peer entry is replayed.

Root controls the sole new actual invocation and records its result and CLOSED
state separately. This package is an actual target binding, not an execution
result or a transfer of the old 252-case qualification.
