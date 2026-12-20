# F32 rank-N alias mutation dispatch

This patch repairs native fill admission for tracked F32 leaves with extended
geometry and an existing native gradient binding. Tensor values, gradients,
Saved records, and Version counters remain in the HIA runtime.

## Change

The previous `f64elementaryfill3132_previous_u1524_rankn_fill_admit` path selected
F32 plain leaves only when rank was at most four. Extending that bound alone
was insufficient: its next binding validator,
`typed_autograd217_binding_valid`, validates the existing half-precision
gradient family. A valid bound F32 rank-N gradient therefore still caused
status 7.

The final replacement admits the existing rank range through 64, and selects
`scanad3845_chain` for the F32 plain-leaf branch when rank exceeds four. That
existing native validator checks the leaf geometry and its native gradient
binding, including incarnation and shape. The original inline binding path
remains in place for rank at most four. Both branches continue through the
original `f32savedfill3836_metadata` checks for exact incoming references,
retained Saved references, view metadata, and shared Version state.

This is one function replacement in `scan3920v1_11`. It adds no public opcode,
function, import, export, host tensor operation, or Python numerical fallback.
The five-edit `source-change.json` also includes the previously prepared F64
detach owner, canonical requires-grad handle, rank-N gradient query, and
rank-N explicit leaf-backward replacements needed by the regression image.

## Rebuild

Use the pinned 31-unit 3924-function basis and full aggregate required by the
existing candidate builder. The output directory must be new.

```sh
python3 -I -S -B tools/current_runtime/f64_detach_owner_v1/build_candidate.py \
  --basis /path/to/native_basis \
  --aggregate /path/to/full-aggregate3924.hepta \
  --change tools/current_runtime/alias_mutation_dispatch_v1 \
  --change-spec source-change.json \
  --output /fresh/path/to/alias-candidate
```

The qualified v5b image is 13,643,776 bytes with SHA-256
`cc79cd6285c2d416d4471e766aa25b65a2b02886ddd4c121fd7ccb55fefa8d3b`.
Its full aggregate SHA-256 is
`7f4d8cfacc8f529c8c8adaba2b416369fd96194720941223505fece90541cb8d`.
The projected source SHA-256 is
`10356592dca8968fd8605ddc260d7aaf63feaae9e83e3931a1d1fd7559607d79`.
The cold build compiled all 31 units, preserved all 26 unaffected object files
byte for byte, and retained the existing limits and 354,192-byte maximum
computed stack path.

## Regression scope

The unchanged 32-case shared-Version matrix passes 28 cases on v5b, compared
with 26 on the preceding v3 image. Both F32 rank-5 alias-mutation directions
now pass: actual shared Storage is changed, the shared Version increments
once, stale Saved backward returns status 6, and gradients and other tensor
state remain unchanged by that refusal.

The additional eight-case matrix passes its three F32 cases on v5b, compared
with zero on v3. These cover ranks 5 and 64 with prebound gradients, status-5
grad-mode fill refusal, a compound fill/backward frame that rolls back its
Storage/Version/gradient changes, recovery of the original graph, and a later
direct Saved mutation refusal. The original frame recovers the exact native
cumprod gradient `[11, 13]` from the prebound `[7, 11]` gradient.

Four original-matrix cases remain failing: both mutation directions for F64
tracked transpose, and both directions for an F64 root whose existing offset
view prevents reenabling gradients. Five additional cases exercise the next
F64 view-owner and root-state repairs and remain failing on v5b. Those cases
are preserved as failures; this patch does not qualify complete F64 views or
complete PyTorch compatibility.

See [SHARED_VERSION_REGRESSIONS.md](../../../tests/f64_detach_leaf_v1/SHARED_VERSION_REGRESSIONS.md)
for the exact suites, frame accounting, source snapshots, and evidence
archives. Intermediate failed candidates are preserved inside the evidence
archive; the active source pair is `original.hepta` and `replacement.hepta`.
