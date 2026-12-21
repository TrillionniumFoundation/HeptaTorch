# Bounded complex `neg`, with complete retained failures

This package implements eager complex negation in HIA and reproduces its complete finite development record. The final source is `8d3e40cb5e6920a83bfa67515ee9ffe6fb39d52cc03eb2305a4d69b4d00f02b7`; the final Linux x86-64 image is `617691f0970840ea249982bb3289cc8dd2877e2c337380bcdc4d7bbb5762cbaf` (14,000,128 bytes). Python selects the native operation and wraps its result. The numerical operation, logical element addressing, output allocation, and result publication run in HIA.

The original 44-case population passes every fixed Torch comparison, as do its 12 request/lifetime controls and two existing real-autograd controls. The expanded 64-case population remains **46 passing cases and 18 failures**. All 18 failures occur while constructing a direct complex `permute`, `transpose`, or `as_strided` view: the recorded request returns status 7 before any negative command is submitted. Those cases remain in the public fixture and replay. The package does not claim complete complex-view support.

## Reproduce from a checkout

Run the portable entry in a new output directory outside this package:

```sh
python3 -I -S -B tools/current_runtime/complex_neg_v1/run.py \
  --output /tmp/heptatorch-complex-neg-reproduction
```

This restores both complete capsules, reconstructs all source products, verifies the three recorded cold builds, and replays every recorded comparison. It performs no new Torch capture, network request, compiler execution, or native tensor execution. Source materialization invokes the unchanged source checker.

To execute the frozen native populations again on Linux x86-64, add `--run-native`:

```sh
python3 -I -S -B tools/current_runtime/complex_neg_v1/run.py \
  --output /tmp/heptatorch-complex-neg-native-reproduction --run-native
```

To additionally rebuild every object from source, add `--cold-build`. The entry uses the original compiler, linker, builder, inspector, and all 14 resource limits. It does not reuse compiled objects. The new build receipt has its own physical identities; all source, object, ELF, and complete linker-request bytes are checked against the recorded final build. The cold build has its original per-stage 1,200-second supervisor limit; the entry does not impose an extra combined 1,200-second limit over all serial phases.

Every invocation requires a fresh output directory. `processes/` contains each exact command, complete stdout/stderr, and terminal status. `report.json` distinguishes a successful reproduction of the bounded implementation from the still-open view failures. A successful entry has status `PASS_BOUNDED_NEG_AND_EXACT_REPRODUCTION_OF_OPEN_VIEW_FAILURES`; `expanded64_all_passed` is explicitly false.

## What is checked

| Population | Saved outcome | Required replay exit |
|---|---:|---:|
| Original NumPy-labeled baseline | 0/44 positives; 6/12 controls; 2/2 real AD | 1 |
| Initial HIA neg against the original NumPy policy | 40/44 positives; 12/12 controls; 2/2 real AD | 1 |
| Initial HIA neg against actual fixed Torch | 28/44 positives; 12/12 controls; 2/2 real AD | 1 |
| Final HIA neg, original actual Torch population | 44/44 positives; 12/12 controls; 2/2 real AD | 0 |
| Final HIA neg, expanded actual Torch population | 46/64 positives; 12/12 controls; 2/2 real AD | 1 |

The original baseline diagnostic used the reader's existing `--expect-unavailable` flag. The public replay runs the same complete reader without that flag and requires its strict exit 1, while checking that the complete comparison results remain identical. The old diagnostic command and terminal are retained unchanged.

The final original population has 58 sessions and 1,648 frames. The expanded population has 78 sessions and 1,760 frames, including every rejected construction and its subsequent cleanup. The unchanged wire reader consumes every request, response, JSONL event, stderr stream, terminal receipt, and tensor observation. Its comparison covers exact raw words, dtype, shape, element count, strides, storage offsets and extents, version, `requires_grad`, and leaf state. Signed zero and NaN payload/sign checks remain exact. Empty strides remain checked.

The output and double-negative output must have independent storage. Their values and metadata are checked after the input and construction parents are released. The public controls include reserved-field rejection, stale handles, size limits, same-frame references, the old complex-negative rejection path, and rejection of the private complex kind for real tensors. Existing real negation and first-order gradients continue through their previous native operation.

The separate view-failure reader proves that all 18 retained failures are status 7 at construction: 12 are opcode 111 and six are opcode 159. It also consumes the complete affected request streams and requires that no opcode 3/kind 60123 command occurred. This is a location of the remaining blocker, not an exemption from comparison.

## Source and build closure

The entry reconstructs the complete chain:

1. Recover the preceding `cd465` conjugation source and toolchain from the archived cold build.
2. Apply the complete v1 neg source transformation to produce `855975` and its 31 units.
3. Apply the complete vector-prefix transformation to produce `8d3e40` and its 31 units.
4. Compare every manifest, aggregate, and unit byte with the independently recorded products.
5. Reconstruct the eleven Python modules, with a whole-file and AST inverse for `_tensor.py` from `e533b08d…` to `83fedb2d…`; the other ten modules remain byte-identical.

The last HIA change replaces one complete function and adds two helpers in unit 16. The other 3,777 existing function bodies and 30 complete compilation units remain unchanged. The final source has 3,780 core functions and 31,808 external calls, under the original 32,768-call limit. All 14 original resource bounds remain in force.

For each of the three recorded cold builds, the product reader checks 66 complete products, all 32 actual tool processes and empty stderr streams, each complete object, ELF headers, the toolchain snapshots, the original input closure, and the complete linker request reconstructed from all 31 objects. The path adapters only remap explicitly recorded original roots to recovered files. Their complete source inverses are checked before execution; they do not transfer historical physical identity.

## Reference and retained originals

`archive/` is the unchanged original capsule: 1,993 logical files and 210,858,087 bytes. `vector-archive/` adds 1,479 logical files and 142,701,726 bytes, including the complete frozen vector session, its 18 failures, the full reference captures, CPU observation, original SDK replies, source and reader derivations, and the root's complete acceptance record. Both use the same content-addressed format and the unchanged `recover.py`.

The actual references were captured once with Torch `2.15.0+cpu`, revision `d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`. The original 44-case report is 975,294 bytes with SHA256 `b71916dfeb39c55dfbf2ea3921fe1cce35c7338ad256fd27f619c8549f02e722`; the expanded 64-case report is 2,328,668 bytes with SHA256 `62d6407d3795ed6805041bc709070321488bdafe2c32359b8682065e1acec154`. Their complete producer inputs, per-case files, environment observations, lock receipts, process records, and transportation SDKs are included. Neither native results nor NumPy expectations were used to construct the Torch observations.

The first public-controller attempt is also retained in `development/entry-v1/`. It completed both restorations, source reconstruction, and the three product readers, then failed because the two old controllers use uppercase `stdout_EOF` fields. It had not executed a new native population. The corrected entry checks that exact historical terminal schema as well as the newer lowercase schema. A content-addressed record preserves all 5,855 files and 657,621,476 logical bytes of the failed attempt, sharing unchanged objects with the two main capsules and storing every new byte separately. The default entry verifies this complete record; `source/verify_entry_failure.py --restore-files` can also expand it when given the two recovered object directories. The original failure remains an exit-1 result.

The expanded reference records CPU capability `AVX512`, 16 intra-op threads, 32 inter-op threads, and complete build/parallel configuration before and after capture. A separate read-only CPU snapshot was captured after the original 44-case run; it is not represented as a historical measurement from that earlier process. The numerical implementation follows the retained ordinary-neg dispatch and TensorIterator behavior for this fixed reference configuration. It does not claim bitwise equivalence for every CPU or dispatch configuration.

The pinned PyTorch source files used to inspect that behavior are under `upstream/pytorch/`, with their full upstream `LICENSE`, source URLs, and revision index. Complete original retrieval replies, including a failed path lookup, remain in the extension capsule.

## Scope

The new eager complex operation covers complex64/complex128, rank 0–4, no complex autograd, and at most 256 logical elements, subject to the current constructors and admitted view paths. It includes empty tensors and the existing strided paths exercised by the original 44-case population. Direct complex view construction still has the 18 explicit failures above.

This is a finite functional implementation and reproducibility package. It does not change the default runtime, qualify the original source33/original35 gates, certify the complete installed Torch distribution, prove arbitrary-owner memory invariants, or claim a complete PyTorch rewrite. Later view or arithmetic successors require their own explicit source/image bindings and actual results.
