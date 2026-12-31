# Fixed Scalar default state and record bounds

This checkpoint runs the unchanged original HIA parser and VM over a complete
34-function closure recovered from the original fixed f16 formal artifact.
The whole runtime contains 4,482 functions and is pinned to 15,710,801 bytes,
SHA-256 `647d8692ce816fc8dba2bb034b53ee0387850ac30bb86c25db75dabe2c270451`.

The actual bounded source-model run exited zero in 21.00107939499867 seconds.
Its controller used 60 CPU seconds, a 90-second wall alarm and 1 GiB address
space. The original native image and Torch were not executed by this check.

## Completed checks

- A disjoint nine-region interval interpretation covers every one of the
  `2^64` encoded header values and accepts exactly the 48 canonical states.
- Every invalid setter value from 48 through `2^64-1` returns 263 along a
  complete source path that performs no memory access.
- All 2,304 ordered pairs of canonical states execute a setter, a query, and
  a subsequent error. The error value contains the default actually written
  by that setter. Another 96 sequences cross from the old setter interface
  into the new query/error interface; 288 invalid-setter witnesses are also
  checked. In total, 2,688 sequences execute 7,488 complete commands.
- Every 4,096-byte model state and every 96-byte reply is compared in full;
  all memory events, actual source calls and input/output buffers are retained.
- Five negative controls reject a missing partition tail, an overlapping
  partition, an unresolved interval branch, a wrong encoding marker and a
  wrong float32 decode.
- Seven complete entry bodies share the same remaining control flow after
  explicit, reversible callee substitutions and three explicit optimizer
  scratch-argument differences. Those different callees are not declared
  semantically equivalent.
- Record extent obligations use nonnegative integer slack identities. Their
  assumptions include the actual admitted record counts, buffer extents and
  untagged output addressing; no unbounded pointer assertion is inferred.

## Complete evidence

`complete-proof-transport/MANIFEST.json` and its four parts reconstruct the
entire 1,756,014-byte gzip, SHA-256
`fd8066f5775df6b6ec632fa2f0d1fb2b508932b481e0857c86aac510fb12d34f`.
Strict decompression yields the complete 82,329,590-byte proof, SHA-256
`e2ff641737e9d7ed0d4a8c9c572611e2fe30c993fcec3c0fd4ab2f99bf544c25`.
Nothing in that proof is replaced by a sample or aggregate-only report.

Run the fixed-source check with an unused output directory:

```sh
python -I -S -B CONTROLLER.py --source /path/to/recovered/runtime.hepta --model ORIGINAL_HIA_MODEL.py --output /path/to/new-proof-output
```

The complete original runtime is recoverable with the sibling
`complete-fixed-native-callers-v1/RECOVER_COMPLETE_FORMAL_CORE.py` and the
five already-published original formal archive parts listed in that delivery.
Its computed raw Git object identifier is not a claim that an additional raw
15 MB blob was uploaded.

This establishes the stated source properties and finite command prefixes.
The live-frame reader still has to bind arbitrary observed prefixes, real
Owners and transaction rollback. Global qualification remains 0 native and
0 derivatives against 2,590 and 688 targets; all 17 subsystem gates remain
unclosed. The two explicit ScalarType declaration profiles are nonadditive.
