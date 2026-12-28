# Complex leaf CFG repair — source records

The source endpoint `0ebe63569723e6590a866461b47af258ae98168d79350a1cdeade2e9ec287b09` passed the original source gate under the actual 180 second / 2 GiB operator limit in **38.007153528 seconds**. Native compilation and execution are pending separately.

## Product change

The patch removes the 62 byte, no-incoming `good` block from `native_complex_named_leaf_valid_r47_v1`. The six reachable blocks, their complete bytes, calls, branches, returns and effects remain unchanged. Only the aggregate runtime, its original `f64_normalization_low_r46_v1` unit and the manifest change. The other 4,458 aggregate functions, 63 full units and all 28 client files retain their exact bytes. ABI, imports, exports, ordered calls and the full 64-unit dependency graph are preserved.

| Count | Original 11000d | Repaired source |
| --- | ---: | ---: |
| Aggregate functions | 4,459 | 4,459 |
| Blocks | 44,325 | 44,324 |
| Instructions | 211,196 | 211,195 |
| External calls | 25,193 | 25,193 |
| Units | 64 | 64 |

The original native compiler failed on the old unit after 45 successful compiler invocations. The fixed compiler's published source requires every declared block to be reachable from its entry. Its empty error streams did not expose an internal failure number; this package does not substitute a source proof for the next actual cold build. Contextual keyword identifiers such as `end` are valid in the original parser and remain unchanged.

## Independent checks and model comparison

The original builder and all 14 limits are unchanged. The added independent CFG check inspects every one of the 4,459 aggregate definitions and 4,487 unit function instances, retaining every entry, target, reachability set, incoming count and block identity. The original parent has precisely the two aggregate/unit occurrences of the known dead block; the candidate has no unreachable blocks. Five patch mutations and separate added-dead-block and undefined-target controls are rejected. Original SSA slot 2047 and complete declaration uniqueness checks also pass.

Both complete original Owner and adjoint models execute unchanged. The first repair source run failed its final comparison because the live Python result used integer descriptor keys 3 and 4 while the historical JSON record had string keys "3" and "4". That 32.237163109 second failure and all its actual records are retained. The corrected comparison permits only seven exactly bound source-identity scalar changes and four specified key-type projections. Each of the four dictionaries checks both full 84-word descriptor lists before changing its keys; the entire model result is then compared. No state, numeric result, call, step or unrelated subobject is excluded.

## Reconstructing the source

Provide the exact frozen 11000d index and its complete 82+28 assembly to:

```sh
/usr/bin/python3 -I -S -B controls/SOURCE.py \
  --base-assembly /absolute/original11000d/candidate \
  --base-index /absolute/original11000d/STATIC_SOURCE_INDEX.json \
  --output /absolute/new-output
```

Use the declared 180 second / 2 GiB execution contract. The output assembly is `candidate/{source82,client14,canonical-client14}`; the complete index, report, handoff and lossless whole-source inverse are emitted separately. `ENTRY_CONTRACT.json` gives the exact interfaces. The recorded `RUN_SOURCE.py` preserves the actual local operator request; it is not a CI path relocation.

## Archive boundary

This package includes the complete executable control closure, original model inputs, replayed complete model records, the full 64-unit ABI/DAG proof, whole-function and control inverses, exact comparison differences, and complete source execution and failure receipts. The 68,491,199 byte source inverse, 56,512,713 byte complete CFG record and other large per-function proofs remain intact at their recorded host paths with full compressed and decoded identities in `ARCHIVE_SCOPE.json`. They are generated and checked by the unchanged archived source entry; the package does not claim to embed these large files.

Both binary model records have exact base64 transport copies. Their raw Git objects must be read as base64 at the publishing commit before publication; the staging ledger marks this boundary explicitly. No historical cold/native score, original-case score, high-rank-complex196 qualification or full PyTorch qualification is transferred.
