# Bounded general-rank typed leaf mapping: candidate 2925

This increment replaces the remaining fixed-active-axis admission limit for positive-stride Half/BF16 leaves with an exact bounded table construction. The complete original 2912 route remains first. Three wrappers change, ten helper functions and three complete old-body aliases are added.

## Fixed source and observed build

- Parent 2912: 9,621,655 bytes, SHA-256 `d902d868cd0676d6877b9cdfd6f791c38a3934be195bda9b932505112562e033`.
- Candidate 2925: 9,657,236 bytes, SHA-256 `9f9cdc6de97a79bb2a21fe39bea8eca2b719080346826ca79c9c619c8440ef06`.
- Observed cold ELF: 11,067,392 bytes, SHA-256 `1f271b6f1e19c2f084739e2601dd0a0386b59d295ee94aac17f18d254f5a9d7f`.
- The unique cold session 60224 exited 0, terminal chunk fa2bbf, with 55 units, 56 native compiler/linker processes and 17 outer inputs. Its complete tool observation is retained under `reports/typed_leaf_general2925_v1/first-cold-observation.json`.

The host went offline before the complete cold originals were archived. A subsequent read (tool chunk 485e58, exit 0) confirmed that the entire temporary build root was gone. The observed successful cold run is distinct from the lost complete raw artifacts and a full artifact binding. This commit does not assert a completed raw archive, runtime numerical qualification, or complete PyTorch compatibility. Any recapture uses a new independent directory and process identity, preserving this original observation.

## Exact bounded algorithm

The new route accepts rank 1 through 64, positive element count at most 262144, positive extents and positive active strides, within the existing complete Storage bounds. Scalar, empty, dense and previously supported routes keep their complete original bodies. Singleton strides remain in the original nonnegative signed range.

The private table uses `64 + 16*N` bytes, at most 4,194,368 bytes. Eight header words precede complete two-word records: physical relative element offset and actual output relative element offset plus one. The complete unchanged checked-offset routine computes both mappings. Heapsort moves whole records, and a strict adjacent-key scan proves exact injectivity. Binary search returns the stored output value, or zero for a hole or out-of-range key. A physical key may legally be greater than the logical element count.

A gradient output must pass the complete original geometry predicate, have the same shape/count/dtype and have span plus one equal to N. This preserves canonical and permuted-dense output layouts and excludes overlapping output geometry. Construction costs O(N*rank + N*log(N)); decoding costs O(log(N)). These are algorithmic bounds, not measured throughput claims.

## Ownership and qualification limits

The original allocator and Hold release functions are unchanged. Temporary geometry tables release their Hold and restore the caller's state[80]. Live plans preserve the existing caller's save/use/release chain. Successful temporary allocation can still change slot generations, extents and other allocator metadata. Restoring state[80] does not prove a whole-Owner rollback. Actual public failure tests must retain the existing host shadow transaction and compare the complete before/after Owner bytes and length. The first terror3 allocator retry semantics remain unchanged.

Plans are private objects constructed by this exact producer. Decoder header checks and the zero-point witness do not claim validation of arbitrary corrupted plans.

The composer independently reconstructs the complete 2912, 2904 and 2895 source inverses, regenerates the complete kernel, checks the whole SSA/call graph and pins the protected original arithmetic/lifecycle bodies. The independent actual-source interpreter at commit 1fe2d4883736874fccad66af29700a9bdfa0629f verifies the complete 29-function closure using explicitly synthetic allocator contracts. Those controls do not transfer native or real Owner qualification.

## Reproduction

From a checkout containing the existing complete image16 support files:

```sh
python3 -I -S -B tools/current_runtime/typed_leaf_general2912_v1/build.py \\
  --parent /absolute/exact2912/aggregate.hepta \\
  --compiler /absolute/stack-module-compiler \\
  --linker-image16 /absolute/stack-linker-session \\
  --output /absolute/fresh2925-build
```

The compiler SHA-256 is `b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f`; the image16 linker is `63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68`. The builder preserves all 17 complete inputs, three actual outer subprocesses, original timeouts, all compiler/linker streams and the original full native artifact contract.

## Recapture and actual six-axis counterexample

A new independent physical cold capture completed as session 55005, terminal 09c195, exit 0. It reproduced the same source and ELF bytes, passed the complete 55-object artifact reader, all 17 outer inputs and three outer subprocesses, and reconstructed the complete 2912/2904/2895 source inverses. All 322 members (297 files, 110,915,124 raw bytes) were saved in the Library checkpoint identified by `reports/typed_leaf_general2925_v1/recaptured-cold-v2/library-create-receipt.json`. The 19,075,549-byte ZIP has SHA-256 `c46a205fe3102e25898e7d01d328025ecd3752839a11b1771664a7c83b57d4ea`. The complete saved path was read after creation, including every member's bytes/mode/type, all SHA-256 values, ZIP and gzip CRC/EOF, and official Library xattrs. This does not reconstruct the lost originals of session 60224.

**Runtime status: HOLD.** The fresh fixed-Torch four-case reference passed, but actual 2925 completed zero of the four native lifecycle cases. The six-axis shape `(2,2,2,2,2,2)`, strides `(2,3,4,8,16,32)`, offset 1 has 64 injective addresses, physical holes 1 and 64, and legal key 65. The original 2912 image rejected its first clone at frame 6 with status 7. Candidate 2925 created the clone and retained its gradient, but the following read-only retained query at frame 8 changed two Owner generation words. The original complete Owner equality assertion correctly rejected it.

The full 699,024-byte before/after comparison observed changes only at byte offsets 144192 (3 to 5) and 160256 (5 to 7). Restoring the temporary Hold and state[80] therefore does not make geometry admission read-only. No numerical or Owner predicate was weakened. The frozen production source remains unchanged pending a truly read-only geometry implementation.

The native failure streams, complete captured Owner readback and cold bindings were observed locally. The host went offline again before the counterexample archive could be created; a subsequent parent filesystem read (chunk 6395e8, exit 0) confirmed an empty temporary filesystem and loss of those raw counterexample files. The exact tool observations are retained in `reports/typed_leaf_general2925_v1/newfour-first-v1/actual-tool-observation.json`. They are not replacements for missing native originals. The four-case source and all original numerical/Version/physical-storage/Owner/release assertions are available under `tests/typed_leaf_general_rank4_v1/`.
