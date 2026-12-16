# Separate workspace resource controller

The seven original76 adapter files remain byte-identical. Their original
temporary-directory execution plan is retained as history. This additional
controller measures the filesystem that actually receives the new workspace
output, while requiring an independent 700 MiB reserve in `/tmp`.

`resource_tmp_v1.py` contains every byte of the previous unexecuted temporary
directory supervisor (SHA
`374ea2d47fd62bfa1674d0e7c3a8419306803b37189ca667513b2f3079eb3f0e`).
`workspace_resource.py` derives the complete workspace version and proves its
whole-file inverse. Only `resources`, `guard`, `main`, selected paths and
resource constants change. The original76 child command, success predicate,
process cleanup, immutable source checks, complete input copies and eager byte
custody remain unchanged. The original adapter, reference, numeric and Owner
programs are not edited.

The workspace filesystem must have at least 1,600,000,000 free bytes before
execution and at least 700 MiB throughout. `/tmp` must independently retain
700 MiB. `MemAvailable` must be at least 3,000,000,000 bytes at startup, with
the existing 512 MiB runtime floor. The complete owned output budget remains
512 MiB with an early stop at 480 MiB. Accounting includes both the prior
`/tmp/HeptaTorch-legacy2537-original76-*` evidence and the selected workspace's
`legacy2537-original76-*` roots.

Planning only records the real filesystem measurements, full derivation,
readable diff and original seven-file identities. It starts no native process
and does not wait in the background. Execution is a separate explicit action:

```bash
python -I -S -B tests/rankn_extensions_legacy_v3/workspace_resource.py \
  --repository /absolute/HeptaTorch \
  --build-report /absolute/extensions2537/build.json \
  --output /absolute/workspace/legacy2537-original76-native-v1 \
  --control-directory /absolute/workspace/legacy2537-original76-control-v1 \
  --plan
```

After the complete source review and resource scheduling, replace `--plan`
with `--execute` to run the original76 native gate, its unchanged captured-Owner
reader, and the complete build checks before and after. A failed resource
condition grants no numerical qualification. Partial results remain retained
and cannot be combined into a full PASS.
