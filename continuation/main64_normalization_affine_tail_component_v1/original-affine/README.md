# LayerNorm and BatchNorm affine-tail static source capsule

This package preserves the frozen self-guarded ordinary F32 `layernorm` and `batchnorm_eval` proposal and its independently checked shared HIA helper. The unchanged input guards restrict the original input to rank 0 through 4. Every original required or optional affine vector retains its own F32, rank-one and requested-length checks. The two wrappers and the helper belong to owner19.

## Local static replay

Run Python 3 from the repository root with a fresh output directory:

```sh
python3 -I -B -S tools/current_runtime/ordinary_f32_normalization_affine_tail_static_r46_v1/replay_local_static.py --output /tmp/normalization-affine-static-replay
```

The output must be outside this frozen namespace. The runner checks every locked member's bytes and mode, then executes only the included static transformation and independent symbolic checkers. It does not run source or ancestor admission, a compiler, a linker, the native runtime or Torch.

The original transforms, verifiers, parsers, HIA bodies and pure effects are included byte for byte. The replay reproduces both complete function inverses, 10 original tail cutpoints, all 11 helper blocks, 14 input-guard partitions, eight vector-guard partitions and the two all-u64 mode domains. Original allocation, optional-affine, channel-view, floating-point, layout and error order remain exact. Both unchanged calls from the original softmin dispatcher are individually bound.

Complete source-level receipts preserve two 82-file source trees, all 14 clients, all 4,396 original ABIs and owners, 4,394 unchanged other functions and 63 unchanged units. The inherited common-to-frozen LayerNorm and BatchNorm contexts remain distinct complete transformations. Their original checks are retained as evidence; this local replay does not rerun those gates.

## History and metadata

Seven original jobs retain all six durable files each, including the independent review's original intake-count assertion failure and complete repair. The verifier correction made before dispatch is distinguished from an actual job failure. Root's complete static acceptance is bound to its original report.

Only operator paths and execution identities use consistent public placeholders. Full original and projected metadata are related by a complete private inverse. Deep complete JSON metadata can use the included lossless typed-node transport. It preserves original quote forms, numeric spellings and hex/base64 boundaries, with full reconstructed-byte pins. Every reconstructed layer and the joined root passed the same strict privacy check. Original HIA, code and pure proof bytes never use this transport.

## Qualification boundary

This separately accepted static increment starts from the frozen 4,396-function plan and records 4,397 functions, 64 units and 24,164 external calls. It is separate from the binary, reduction, unary, gather and NaN/PReLU increments. All 14 original resource limits remain fixed. No new source, cold-build, machine-code, image-size or behavior qualification is claimed. The prior common image deficit remains 86,016 bytes. Earlier stopped domains remain unchanged.
