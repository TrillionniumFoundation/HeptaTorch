# Original integer gates on the native 1660-function image

This increment executes ten complete, unchanged integer test populations against the
standalone `half_unary1660` native image and then runs their original independent
evidence readers. [qualification.json](reports/qualification.json) records the
actual results. In particular, the previously restored but unexecuted
**all_reduce1353** gate now has a fresh native execution and independent replay.
No successful execution on the earlier 1646-function image is transferred here.

## Complete populations

| Component | Original recipes | Selected operations | Matrix-program frames |
| --- | ---: | ---: | ---: |
| All-axis I64 reduction | 1,263 | 5,052 | 4,186 |
| I64 unary | 1,295 | 5,180 | 4,006 |
| I64 bitwise binary | 2,559 | 7,677 | 8,109 |
| Explicit-layout I64 binary | 2,401 | 7,203 | 7,599 |
| Default-layout I64 binary | 2,559 | 7,677 | 8,109 |
| I64 comparison | 2,566 | 15,396 | 8,491 |
| I64 index_select, original main | 3,948 | 3,948 | 11,968 |
| I64 index_select, original supplement | 346 | 346 | 1,049 |
| Single-axis I64 reduction | 1,334 | 108,368 | 11,052 |
| Dimension-list I64 reduction | 489 | 47,694 | 16,247 |
| **Total** | **18,760** | **208,541** | **80,816** |

The complete programs also preserve 1,140 invalid-axis selections and 259
separate resource/protocol frames, giving **81,075 passed native frames**.
The matrix programs use 1,075 native processes; the separate control gates
retain their own processes. Thirty native/control/reader stages run serially,
with one actual native worker at a time.

The populations are literal original recipes. Arithmetic operation 149's
explicit output-layout gate and operation 150's default-layout gate remain
separate. The index_select populations are the original 3,948 and 346 recipes,
not the unrelated smaller collection.

## What the adapters change

`adapters.py` and `run.py` bind the fixed cold-built 1660-function source,
all 31 object files, the final ELF and the frozen standalone build reader.
They reuse the original programs' full main functions with only explicit
build-reader substitutions and successor function-census substitutions.
Each executed controller is inverted byte-for-byte back to the complete
original source. All non-main function and class bodies are identical,
including every numerical, reference, physical-owner, lifecycle, refusal,
allocation-failure and recovery predicate.

The fixed source manifest contains 91 byte-identical original Git blobs and
13 frozen admission/custody helpers. The four files in this adapter directory
are also captured before execution and checked again after execution.
The original and executed controller bytes are retained with each native run.
Reader stages require the exact successful native receipt, identical full
source population, exact reference files and the same fully bound image.

This is standalone admission through the original
`tests/rankn_half_unary_v1/check_build.py`; it does not relax a registry check
or treat an older registry entry as qualification for the new image.

## Reference and physical evidence

All ten original reference readers actually run before native execution.
`references.json` pins the entire observation, report, provenance and
process collections. Six archived reference families retain their complete
original archive-member recovery proofs; index_select retains its fresh
original collector's complete private-installation before/after custody.
Unary and bitwise retain the already fixed private reference collections.
No Torch sampling or Python numerical implementation runs in this increment.

The fixed reference is actual CPU PyTorch 2.15.0+cpu,
git `d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`.
Native values are computed by the newly bound HIA machine code.
All original raw request/response streams and all originally archived Owner
bytes are replayed with the unchanged original independent readers.

The historical archive scopes remain explicit. All-axis reduction archives
seven structural matrix cases and seven lifecycle sequences; its reader
verifies 250 rejected transactions, 15 read-only transactions and
174,756,000 rollback bytes. Unary archives 80 physical matrix cases and
retains four actual allocation failures with four recovery results at
48 MiB. Binary, default binary and comparison retain their original 14,
172 and 179 physical matrix-case scopes. Bitwise retains 172 physical
matrix cases and its lifetime controls. These older suites do not archive
an Owner snapshot for every numerical recipe, and this increment makes no
such claim.

The comparison, single-axis reduction, dimension-list reduction and
index_select resource/protocol programs remain separate original programs.
Their independent resource readers and the original available reader
negative controls are included. Complete Owner rollback, live view/output
ownership, read-only operations and successful recovery remain original
assertions, not labels assigned by this wrapper.

## Reproduction

The CLI requires an explicit profile, exact cold-build report and binary,
a fixed reference directory and a fresh output. For example:

```sh
python3 -I -S -B tests/rankn_integer_half_unary_v1/run.py \
  --profile half_unary1660 --component all_reduce --mode native \
  --binary /home/qq/heptatorch-work/20261213-b0926bb42477/builds/half-unary1660-cold3/native/heptatorch \
  --build-report /home/qq/heptatorch-work/20261213-b0926bb42477/builds/half-unary1660-cold3/native/build.json \
  --reference /home/qq/heptatorch-work/20261213-b0926bb42477/integer-extended-original-references-r1/all_reduce/reference \
  --output /path/to/fresh-all-reduce-native
```

Use `--mode replay --execution /path/to/fresh-all-reduce-native` and a fresh
JSON output for the independent replay. All ten component names and all
original modes are declared in `adapters.py`; the committed actual driver
lists every argument used for all thirty stages.

The exact source SHA-256 is
`6734abfe57f487bcb6df5cdfdfea1df794d1a9c647fe0d4c20745c40c4d30904`;
the ELF SHA-256 is
`a8c0a92dd6e472e925248fbfb247ede389af9886fc74dccd586bb27cc2403a3b`.
Compact reports live here; full raw frames, Owner records, native processes
and process streams remain under
`/home/qq/heptatorch-work/20261213-b0926bb42477/acceptance/integer-half-unary1660-r1`.

## Qualification boundary

These are ten original integer populations executed on this one image.
They do not qualify all PyTorch APIs or all dtypes. Earlier 1646 evidence,
the historical failed 1396 huge-empty constructor gate and the separate
explicit 1646 F-domain regression remain unchanged. Neither of those focused
huge-empty executions is counted or relabelled as a 1660 execution here.
The new half unary production family and floating families have their own
separately recorded qualification.
