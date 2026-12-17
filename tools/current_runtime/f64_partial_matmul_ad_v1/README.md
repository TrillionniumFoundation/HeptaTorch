# F64 matmul partial backward, standalone 2859

This donor adds F64 matmul input-chain support to the existing command 58 partial-backward interface. Command 57 retains its existing atomic transaction contract. It is a standalone donor for the integrated runtime, not a claim that 2859 replaces the integrated baseline or that all PyTorch is implemented.

Command 58 writes the existing 32-byte payload `[runtime_error, completed_nodes, completed_leaves, failing_internal_op]`. A saved-Version error (6) or freed-Saved error (10) has a successful packet envelope, commits the completed gradient effects, and stops the remaining packet suffix. Admission failures still roll back the packet. The frontend must consume this committed result before raising its corresponding exception.

The implementation applies retained-gradient hooks before checking a ready node's Saved state, releases Saved state when a node completes with `retain_graph=False`, merges shared input contributions before their VJP, and gives independently ready leaf accumulation priority. It adds nine helpers under `f64partial2850_` and changes only `partial_command`. Non-F64 or non-matmul roots use the preserved original command implementation. Existing global F64 seed behavior is preserved.

## Frozen identities

| Artifact | SHA-256 |
| --- | --- |
| Complete 2850 parent source | `a570c2f9dcb71bb73c7267c05bf65973a8a4f93d492b731143e452795d8e990f` |
| Complete 2859 source, 9,511,653 bytes | `641993b6bb66c198814ef2cd96a6dccf76be2cf0ebff7339a82c89d6133dc786` |
| Cold-built native executable | `504f9b2a48c9215ee9e933752b80c3bb9b619fbecf71a450f865f73e4e27fdbf` |

`compose.py` checks the complete parent inverse, native call arity and DAG, and the unchanged external ABI. `source-admission.json` records these source checks; it does not itself attest native execution. `observed-standalone.json` indexes the separately executed tests and exact report identities.

## Executed scope

| Population | Cases | Transport frames | Complete Owner endpoints |
| --- | ---: | ---: | ---: |
| Original unary-input matrix through command 58 | 44 | 4,340 | 8,680 |
| Added partial-error ordering and retry cases | 20 | 1,556 | 3,112 |
| Original command 57 atomic population | 44 | 4,288 | 8,576 |
| Admission, rollback, prefix/suffix and F32 fallback controls | 6 | 55 | 110 |
| Total | 114 | 10,239 | 20,478 |

The first two populations compare 64 cases with actual pinned PyTorch 2.15.0+cpu (`d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`), AVX2, one thread, and all 11 original provenance checks. Comparisons include exact logical/storage bytes, layout, gradient identity, Version, and error-time gradient effects. The 44 atomic cases keep the original atomic ABI expectations and explicitly retain its eight error-side-effect differences from PyTorch; they are not counted as another 44 full PyTorch equivalence cases.

The first 20-case native run exposed an observer expectation error: a root that fails Saved-Version checking before completion keeps its Saved state and fails again with Version error 6. The observer initially expected freed error 10 on every retry. The corrected observer follows the unchanged actual PyTorch exception and the existing release-on-completion rule. The original failed report and runner are preserved in `native2859-partial-errors20-v1`; fixed reference and case bytes were not changed.

## Reproduction

Run `compose.py --parent <complete-2850-source> --output <new-source-directory>` with isolated Python. Feed the resulting aggregate into the repository's unchanged `integrated_is_set_to1317_v1/partition_portable.py` and `linker_image16_v1/portable.py`, using the fixed compiler/linker recorded by `build.json`. No object reuse or Torch runtime call is involved in the HIA native build. The companion tests are in `tests/f64_partial_matmul_v1`.

This scope does not establish complete Python/C++ frontend coverage, all nested autograd DAGs, all dtypes, general transcendental numerical parity, or PyTorch's allocation-failure side effects. These remain separate compatibility work.
