# Public Tensor.grad_fn connector, native types 1–4

This source increment connects the existing public fourteen-module client to the existing read-only Node ABI. It inserts the original immutable Node wrappers, type mapping, weak session cache and Tensor.grad_fn getter from the fixed paired client. Existing public backward, ACK, partition, mode and native inspection methods retain their complete bytes. Only TensorSession.__init__ gains the weak cache line; all fourteen modules round-trip exactly.

The original connector deliberately recognizes only the established type codes: 1 TransposeBackward0, 2 PermuteBackward0, 3 AsStridedBackward0, and 4 CloneBackward0. The separate mul5 subdirectory records the later enum extension and its stricter kind/provenance/fresh-epoch requirements. Its native qualification is separate.

## Source application

Run the applier with unoptimized isolated Python and an absolute directory containing the fixed fourteen heptatorch modules:

    python3 -I -S -B tools/current_runtime/public_grad_fn_r43_v1/apply.py \
      --basis /absolute/fixed-client/heptatorch --output /absolute/new-client

The --reverse option accepts the produced heptatorch directory and writes a fresh parent directory. Both directions verify the full module set, exact source pins, the complete Tensor byte inverse and all input bytes plus nine physical identity fields.

## Actual native qualification

The lowrank8 evidence uses the source-matched V30 image, 15,077,376 bytes, SHA256 374b538aa4835839943a6599375f07a4d7a00c739e87e84562cb60efa197ee93, and the complete connector client index 848b7ee4cdad34f02f4f79bcfbcf9b7a98290bb1ceed5574d8472c4239032196.

Eight cases (F32/F64 × the four Node types, rank 2) passed. Each observes 32 held-identity getter repeats, immutable Node fields, non-owning native references, parent release with a live view, explicit stale-handle rejection, generation separation and collection of weakly cached Python wrappers. Every case independently audits and releases all wrappers, checks handle revocation, closes native streams and replays all raw requests and responses. The external original owned-process supervisor also confirmed complete child cleanup and stream closure. The full native report is 3370 bytes, SHA256 0058cf566d366551ebf2a9b35ffd645db4d2124dfd9ab037ae1aa0ee54c60fe6.

    python3 -I -S -B tools/current_runtime/public_grad_fn_r43_v1/native8.py \
      --repository /absolute/repository --client /absolute/new-client \
      --binary /absolute/native/heptatorch \
      --expected-image-sha256 374b538aa4835839943a6599375f07a4d7a00c739e87e84562cb60efa197ee93 \
      --output /absolute/new-native8-evidence

This eight-case result is an ABI and lifecycle qualification. Rank-N queries, Mul type 5, post-backward getters and actual Torch no-grad view rebase observations are separately frozen populations; the lowrank8 result does not establish those extensions. Full PyTorch compatibility remains incomplete.
