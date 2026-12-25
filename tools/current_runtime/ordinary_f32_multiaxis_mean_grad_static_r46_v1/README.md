# Ordinary F32 multi-axis mean: gradient composition static proposal

This package preserves the isolated gradient proposal v2 on the frozen no-gradient mean proposal, whose source parent is the completed 4402-function tree. The helper and public client change are original bytes. This is a static source and recorded-object package, not a linked runtime or a numerical test result.

## Implemented proposal and scope

The existing command entry and helper ABI remain unchanged. Operation 8 selects mean. The req0 branch retains the original no-gradient implementation. The req1 branch uses the existing native sum node, a req0 constant denominator, and the existing F32 division path. It produces a real Div -> Sum graph. It does not relabel that graph as MeanBackward.

The scope is ordinary F32, rank 0 through 4, numel at most 262144, every axis extent at most 262144, and successful admission by the original sd_plan and existing dtype/layout contracts. Rank alone is insufficient. For example, an empty input with shape (0, 262145) is already rejected by the original sum planner. Original dimension normalization, negative axes, duplicate-axis rejection, empty-axis-list meaning, keepdim behavior, and dtype restrictions remain bound by the complete unchanged client and planner contracts.

The denominator uses saved rank, mask, and size values written by sd_pack_metadata. Original no_grad recording clears the requires field; it does not discard the saved rank and mask. Sum, constant denominator, and division use the original record, retention, Saved, publish, and graph-collection routes. The complete contracts and typed proofs are included. No original error check is claimed stronger than its actual implementation.

The client change removes exactly the previous 151-byte rejection of a gradient-requiring multi-axis input. Original single-axis behavior and higher-order create_graph rejection remain unchanged. Owner 22 remains at its 256-signature limit. Owner 27 preserves the existing 229 signatures and adds five imports of already existing functions, reaching 234 signatures; no new ABI or export is introduced by this gradient increment.

## Recorded compilation facts

The one original owner-27 measurement used the fixed compiler and original 14 limits, a 330-second outer budget, 4 GiB memory limit, and two 120-second compiler children. Both children exited successfully. The package contains both complete recorded ELF objects as bounded, lossless zlib/base64 data.

| Recorded owner 27 measurement | No-gradient parent | Gradient v2 | Difference |
| --- | ---: | ---: | ---: |
| Executable text bytes | 755667 | 759336 | +3669 |
| Object file bytes | 867328 | 873312 | +5984 |
| External relocations | 876 | 882 | +6 |
| Helper symbol bytes | 7374 | 11043 | +3669 |

The owner-22 source is byte-identical to its already measured no-gradient source. Its existing recorded object is included and verified; it was not recompiled for this proposal. The original before object for owner 27 exactly matches the earlier no-gradient after object.

These are object and ABI compilation facts. No full image size, complete cold build, numerical accuracy, gradient behavior, Owner replay, or version-mutation qualification follows from them.

## Local replay

From the repository root, run:

~~~sh
python3 -I -B -S tools/current_runtime/ordinary_f32_multiaxis_mean_grad_static_r46_v1/replay_local_static.py --output /tmp/mean-grad-static-review
~~~

The output directory must not already exist and its parent must exist. Python 3.11 or later and the standard library are sufficient.

The CLI verifies every LOCK member, raw UTF-8 bytes and Git blob identity, all 82 included parent source files, all 14 actual clients, both complete parent inverses, unchanged ABI/owner/import relationships, original 14 limits, the original no-gradient proof and gradient-v2 typed proof, full caller and lifetime contracts, complete measurement-controller/request/launch inverses, and recorded ELF text, symbols, relocations and compiler-result metadata. The base source files and ELF files are decoded with fixed bounds and checked against their complete hashes. Neither is executed as a native program.

Contract dependencies are checked by complete original bytes and builder header/typed ABI. The package does not claim that its bounded READBUF parser typechecks every unchanged dependency body. The changed helper is checked by its original full verifier.

The CLI prohibits compiler, source-admission, cold-build, native, Torch, network, and subprocess execution. It writes only a new REPORT.json beneath the requested output directory. A successful local report is not an autograd or numerical result.

## Historical evidence and public projection

The original static-v1 checker failure is preserved. Its incorrect inspection expected the spelling 'if create_graph:'; v2 instead checks the unchanged Tensor.backward AST containing _flag(create_graph, "create_graph"). The complete old and corrected verifier, exact repair, original full stdout/stderr, and all six original durable-file identities are retained. The product helper, transform and client were unchanged by that checker correction.

Selected original no-gradient publication evidence, all three earlier static failures, complete verifier/controller repair records, and fixed upstream mappings are copied without changing their published bytes. Private packaging controllers and requests remain preserved privately with exact original identities; the public package does not claim to replay those private programs or requests.

Private host, absolute workspace and launch identifiers in metadata use reversible aliases. The original raw streams were read as bytes before projection; they were not recovered by JSON reencoding. The native HIA bodies, transforms, verifiers, exact upstream source, and recorded ELF bytes are unchanged.

## Open compatibility and qualification items

MeanBackward identity, exact next_functions, and associated visible Saved metadata are not implemented by this Div -> Sum proposal. A dedicated mean node is a separate implementation task. The package contains that explicit scope assessment rather than a renamed gradient function.

The fixed upstream TestCommon.test_variant_consistency_eager mapping selects the original CPU float32 sample specifications and original forward/input-gradient comparisons. Its 20 specifications are a mapping only; no samples or qualification results are generated by this CLI. Those original tests do not check MeanBackward identity. The original mean numeric mapping and empty-slice assertions are also retained without claiming they ran.

Actual forward values, gradients, graph lifetime under real operations, version checks, Owner messages/replay, and a linked common image remain unqualified for this isolated gradient proposal.
