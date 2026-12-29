# Complex32 integer copies: native HIA repair

This increment fixes the six frozen low-rank Complex32 cases 2448, 2451, 2454,
2457, 2460 and 2463. A tracked Complex32 input now copies to bool, uint8, int8,
int16, int32 or int64 without retaining a gradient on the output. Both complete
clients match the fixed PyTorch observations for all 30 selected original cases,
including the previous 24 conversion/layout/autograd controls. Complete original
Owner capture, cleanup audit and byte-for-byte native replay pass for both clients.

## Implementation

Only `cast_public_to_copy_r48_v1` changes. The new route requires source dtype 13,
`requires_grad == 1`, rank at most four, one of the six integer/bool targets, and
the original preserve/contiguous mode. It applies the existing complete
`normalization_cast_graph_r46_v1` validator before calling the existing native
`half_copy_tensor` numerical conversion. All other inputs retain the original
public branch. No client code or numerical fallback is added.

The owning module gains one explicit import of `half_copy_tensor`. The physical
unit and aggregate function have complete reversible edits. Only the runtime,
owning unit and manifest change; the other 107 source/client members stay identical.
The complete source population remains 82 runtime/build files plus two 14-file
clients. The original 64 modules, fourteen limits, ABI/DAG checks, declaration
uniqueness, CFG reachability and SSA checks pass. The maximum SSA slot is 2045.

`VERIFY_ADMISSION.py` extracts the exact new pure scalar predicate and executes
it with the pinned existing HIA interpreter. All 64,000 combinations of dtype,
rank, memory format and gradient flags match an independent set-membership
specification; all eight deliberately broken predicates are rejected. This
component does not model the allocation, copy or graph validator. Those execute
in the independent native original-case runs.

## Measured result

The selected source-v2 endpoint has runtime SHA256
`521f65df45ae8ba0596f9c705c1779074c4013293001173e14d078468e789e37`.
Its fresh 64-object compile and link complete in 20.564522 s, producing image
`0aa03aaaf6669e308daab1efa96dfb669ebe0f252c072c5c7e4bf46db5955d83`.
The image is 16,764,928 bytes, leaving 12,288 bytes below the original 16 MiB cap.
The build wrapper observes the original 4 GiB address-space limit and 600 s CPU
limit, and uses a 600 s alarm. The process launcher also requests 4 GiB containment.

| Client | Original cases matched | Differences | Elapsed seconds |
| --- | ---: | ---: | ---: |
| Canonical | 30 / 30 | 0 | 28.609803 |
| Matching | 30 / 30 | 0 | 30.910322 |

The unchanged diagnostic controller uses 180 s CPU/wall and 2 GiB address space.
It reads the complete frozen 3043-case plan and reference, selects the explicit
case IDs, executes the original observation and comparison functions unchanged,
and permits only the capture and replay executable children. Original warnings,
values, gradient metadata, error behaviour and Owner state are compared.

The first attempt also admitted complex64 and complex128. Twelve tests reached
the separate `complex_element_address_v1` no-gradient restriction and returned
status 9. That attempt is retained under `attempt1/` and in the exact result
records. The final route preserves those types' previous behaviour; fixing their
tracked reads remains separate work.

## Reproduction and evidence

From the repository root:

```sh
python3 -B tools/current_runtime/complex_integer_cast_r47_v1/VERIFY_ADMISSION.py \
  --output /tmp/complex32-integer-admission.json
```

`INTEGRATE.py --source-index INDEX --guards ORIGINAL_GUARDS --output FRESH_DIR`
applies the exact complete function and import change to a fresh complete110
assembly. The default index pin names the immutable C32 source-v5 parent. For a
subsequent composition, `--source-index-sha256 SHA` pins that complete parent;
the original cast function must still match byte-for-byte. The included
`original-guards/` contains the six exact structure-verifier inputs. The native
requests and complete selected observations are retained in the operator archive.

`ACTUAL_RESULTS.json` binds both successful final runs and both failed earlier
runs to their source, image, cold build and original Owner/replay records.
`records/PROCESS_TERMINALS.json` contains authoritative successful build and final
native process terminals. `records/EVIDENCE_INDEX.json` and
`EVIDENCE_LOCATION.json` identify every member and the immutable operator archive
containing the exact controls, full structure proof, build records and selected
native reports. Full wire and Owner snapshots remain at the independently pinned
paths in the native reports. The archive is not embedded again in this directory.

These are native component results. They do not establish complete SOURCE
semantic admission, complete original3043 agreement or full PyTorch API coverage.
High-rank integration and the complete original257 rerun use separate source and
image identities and require their own results.
