# Native rank-N Tensor: actual 1347 candidate

This increment closes the compiler blocker in the existing rank-N Tensor draft and executes the resulting complete HIA runtime. It does not qualify the entire PyTorch API, high-rank autograd, or general high-rank operators. The default 800-function runtime remains separate until the required complete successor regressions pass.

## Implementation and exact identity

The [portable source package](../../tools/current_runtime/rankn_tensor_v1/README.md) reconstructs the complete 1,347-function source from the fixed 1,317-function parent. The original 1,346-function draft passed one buffer through two mutable arguments in two copy blocks, which the unchanged compiler rejected. A single-buffer copy helper resolves both sites. The other 1,345 draft function bodies remain byte-identical. The composer verifies complete candidate-to-draft and draft-to-parent inverses; the original failure remains published.

| Artifact | SHA-256 |
| --- | --- |
| Complete HIA source | `085c515adebe208413a331fff5a2324ecfaed8253391acdfa0228a8f0ea6d16e` |
| Complete native executable | `5817ac86683f533180ee74daccb62ed74a3cd3e5ff51adae099ef57db4a50260` |
| Compiler | `b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f` |
| Session linker | `761a941fd7a2d53eb9b45869fcfc20e970640e9dd11d60f7c61a89812b61d74e` |

Two independent cold builds compiled all 26 objects from complete sources and linked the complete executable. All 52 object files, corresponding source files and both complete executables were read and compared byte for byte. All 54 compiler/linker processes exited 0 and reached stdout/stderr EOF. No object reuse or tool-limit increase occurred. The maximum stack path is 160,608 bytes, or 164,704 bytes including the unchanged reserve.

The complete original build reports and [physical comparison](two-cold-physical-comparison.json) are in this directory. These reports record actual build identities; the larger generated objects and executable are reproducible using the source package and fixed external tools.

## Native qualification on this exact executable

| Gate | Actual result | Complete code and evidence |
| --- | --- | --- |
| Independent PyTorch 2.15.0 reference and rank-N Tensor lifecycle | 1,656 cases; 25,019 protocol frames; 35,123 physical Owner observations | [Reference, observer and native qualifier](../../tests/rankn_tensor/README.md) |
| Actual resource exhaustion and recovery | Fixed 56 MiB address-space limit; two actual OOM refusals; capacity recovered after non-LIFO release; 130 stale handles refused; 408 frames | [Resource controls and reports](../../tests/rankn_tensor/README.md) |
| Legacy dispatch, cross-representation aliases and global reset | 36 native sessions; 314 frames; 28 positive-controlled legacy guard sessions, both alias directions and F32/F16 reset variants | [Source review and native scope gate](../../tools/current_runtime/rankn_tensor_v1/REVIEW.md) |
| Legacy numerical/autograd coexistence | Fixed 1317, 1347 legacy-only and 1347 mixed contexts; 423 frames; 1,494 assertions; 18 common observations identical | [Coexistence and independent complete replay](../../tests/rankn_legacy_coexistence/README.md) |

The Tensor gate covers every rank from 0 through 64 and all six supported dtypes: F32, Bool, I64, F64, F16 and BF16. The versioned 147 interface creates, queries, reads, copies, releases and aliases tensors with dense, gapped, permuted, broadcast, empty and singleton geometries. High-rank metadata uses a separately owned geometry allocation; the old 672-byte descriptor and rank-0-to-4 inline representation retain their layout. Legacy operators refuse unsupported high-rank inputs with complete transaction rollback.

These suites compare physical Owner bytes for read-only operations and failure rollback. The main matrix compared 1,276,417,824 rollback bytes and 8,104,484,256 read-only bytes. Resource controls compared another 2,251,647,552 rollback bytes. Exact executed references, source identities, process receipts and full request/response/Owner records are preserved in the linked evidence archives.

## Boundaries retained

The draft's original compile failure, early test-side dtype and implicit-weak-reference expectation errors, and the preliminary 24 MiB resource observation are retained. At 24 MiB, transaction cloning can itself exhaust memory, including on a read-only query. The passing 56 MiB release/recovery test does not establish recovery at arbitrary address-space limits.

The legacy coexistence and scope gates do not replace the original 35-group / 16,365-case suite, the separate 1,124-case F64 view suite, or all successor activation and derivative regressions. Those required full gates remain explicit work. High-rank arithmetic, broadcasting, autograd, device backends and complete operator contracts are separate implementation tasks. The project-wide denominator remains 2,590 native declarations, 688 derivative declarations and 17 system contracts; this component qualification does not change their complete-contract closure counts.
