# Static Owner reachability under the original linker capacity

This pass retains every core function reachable from the fixed native Owner `step`/`close` exports and the unchanged RNG exports. Calls resolve within their own module before global imports, so `rng03.getr` and `core.getr` remain distinct. The producer refuses any instruction outside the reviewed static-operation set, any unresolved call, or any altered support module. Every retained function body and its order remain byte-identical. The complete removed function bodies and original order reconstruct the original source exactly; five corruption controls exercise that verification.

For the actual 3730-function binary64-constructor source, 200 unreachable core definitions occupied 1113869 bytes. Its reachable source contains 3530 functions and 10880809 bytes, SHA-256 `8b93991ab1ed5ba12f48eaa0d362b7390b8296f7698fe8a42847620865c6c65c`. Both original support modules remain unchanged.

The same capacity planner reduced 32 units to 29 and external relocation call sites from 32597 to 29845, leaving 2923 entries under the unchanged 32768 bound. The actual paired native builds produced the identical 12619776-byte image, SHA-256 `5b22d26842b7b4b2565684b9f27f68748f7782d09b0fbb441a1540ec2dad49a5`. All 62 source/object/link/image products matched byte-for-byte. The image is 999424 bytes smaller than the unprojected component.

The new image then executed the complete immutable stream of 9748 public requests from the preceding qualified constructor component. All 1277184 response bytes matched the original stream exactly. Exit was 0, both EOFs were observed, stderr was empty, and every source/native/reference input remained unchanged. The portable replay reader was executed separately with the same result.

This is a projection for that closed native entry ABI, not a claim that arbitrary core symbols are independently linkable after removal. The full original source remains an input and is retained in the evidence archive. New functionality must first be composed into the full source and then projected again. The binary64 optimizer arithmetic stage, full original14/original35 gates and whole PyTorch rewrite remain open.

## Reproduce the projection

```sh
python3 -I -S -B project.py --source /absolute/3730-aggregate.hepta --source-sha256 ede92c1273a4b0057b055f30d894da7cc21cd70eb13ea80084d059aba8a6bb25 --builder /absolute/adam_scalar64_persistence_v1/capacity/frozen-builder/tools/current_runtime/integrated_is_set_to1317_v1/build_portable.py --output /absolute/new-projection
```

Use the unchanged `adam_scalar64_persistence_v1/capacity/partition.py` and frozen image16 builder on the projected aggregate, with profile `adam-scalar64-reachable-v1` and prefix `scalar64live`. Execute `replay_frozen_session.py --binary /absolute/new-native --source /absolute/new-projection/aggregate.hepta --session /absolute/original-public-session --output /absolute/new-replay`. The complete archive retains the original source, removed bodies, source units, both actual native builds, compiler/linker inputs, original request/reply stream and both actual replay outputs.
