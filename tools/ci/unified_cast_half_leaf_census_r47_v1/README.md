# CI16: typed half leaf census source integration

This separate workflow runs the complete, unchanged CI15 command and then the
fixed `typedclone2711_leaf_census` source increment. The original CI15 package,
the recursive CI13 package, their commands and resource limits, and both old
workflow files remain byte-identical. `PRESERVED_ORIGINAL15.json` contains the
complete original CI15 program, input declaration and workflow, plus every
original package member identity and the sole added-stage declaration.

## Entry and resources

```sh
/usr/bin/python3 -I -S -B \
  tools/ci/unified_cast_half_leaf_census_r47_v1/RUN_CI16.py \
  --repository /absolute/complete-checkout \
  --output /absolute/fresh-output-outside-checkout
```

The wrapper requires an actual GitHub Actions identity, an exact checkout,
cgroup v2, and passwordless sudo for the original transient systemd supervisor.
It executes the original CI15 in its own Python process, which keeps its
materializer audit hooks isolated. All fifteen original stage budgets remain
unchanged. The one new source stage has a 180-second wall limit and a 2 GiB
MemoryMax. It uses the unchanged 13,607-byte supervisor and 2,286-byte observer;
the actual runtime limits and both output streams are recorded and checked.
The coordinator does not claim an independent memory cgroup. The sum of stage
budgets is 3,180 seconds and the job retains the existing 60-minute ceiling.

The new workflow has its own concurrency group and precise main-push paths.
It does not cancel other workflows or restart any old job. The upload step
always retains the entire output directory, including failed controls and raw
outputs. The old CI13 and CI15 workflow files are inputs and are never edited.

## Fixed source and complete identity

The original increment is the 24-file package
`tools/current_runtime/half_leaf_accumulategrad_census_r47_v1`, published at
`f7245f5c8ac4e625f55d647985a0f0e07e8cbfe6`. Its whole HIA function, original
control, 191-state model, case397 census, source indexes and control revision
are compared byte-for-byte with the explicit portable source package
`tools/current_runtime/typed_half_leaf_accumulategrad_source_r47_v1`.

The new source stage consumes the actual CI15 capacity index and all 110
physical source/client files. The portable entry allows only the recorded
path and provenance-locator projection; every member byte count and SHA256,
all other index fields, the original 64-unit/14-limit checks and complete
source inverse remain exact. The supplied index is preserved verbatim.

The fixed parent is index 37,694 bytes,
`51ebf3923133a99beb026ce74218b25284c259bdfb54b13ce907c39019ea3a8d`.
The fixed resulting source identity is index 38,636 bytes,
`0d7b2fdbc62fa13893b07bce6532a82c2c89261f545cc40e9693d0a176d98eb6`.
Physical output paths give each new run its own index bytes. The resulting
110 file identities must still match the recorded endpoint exactly.

After execution, the wrapper independently rereads all fifteen original
stage receipts and their complete source proofs, then checks the new whole
function forward and inverse, all 110 inverse members, all 4,453 function
ABIs, all 64 units, the unchanged 63 other units and all 28 clients, the
original module DAG, and the unchanged 191-control/174-rejection source
model. It preserves the original interpretation of external call counts.
The expected source counts are 4,453 functions, 44,663 blocks, 211,096
instructions, 25,250 external calls and 64 units.

## Evidence and limits of this preparation

`INTERFACE_REVIEW.json` records the actual Python AST/compile and pure index
metadata checks for the complete 37,713-byte runner and the portable entry.
The original 36 main `need` calls remain in the same AST order. Actual CI15
index projection, child-index projection and four metadata rejection checks
passed. This review did not invoke any package main, HIA model, source gate,
compiler, linker, native executable or Torch.

The newly assembled CI16 workflow has not executed at package preparation
time. The recorded original source result and separate native investigations
are not transferred into this run. A future CI16 success establishes the
fresh source-only chain and recorded bounded source model; it does not establish
cold-build, native numerical, lifecycle, full SOURCE or full PyTorch admission.
