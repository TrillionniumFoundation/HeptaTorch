# Combined HIA core: 3,646 functions

This source combines the two weighted-loss NaN corrections, corrected L1 result publication, dense F32/F64 Adagrad, and default-dtype no-AD F32/F64 cumsum on the exact Saved3595 parent. It replaces six distinct original functions and adds 51 distinct functions. All other 3,589 original bodies remain byte-identical. Each complete component and the complete parent are reproduced and inverted by the source gate.

Actual job `1a28a98fa6f-774e-62bf` succeeded. The full source gate ran in the build. Both independent native builds used 32 units and produced 103 byte-and-mode-identical products each, under all unchanged resource limits with 45 samples. Source: 11,747,550 bytes, SHA256 `01ea7d64bb424bd1b3728f1c5b569428f2f0c5de6a47b797aa5529d1a33f2641`. Image: 13,303,808 bytes, SHA256 `0eb5dbf812a22635d3f8dc4927fee61b434390655fb117e0b4f3a0df2bd4e76a`.

Emit source with `python3 -I -S -B compose.py --parent /absolute/path/to/Saved3595/aggregate.hepta --output /fresh/output`. `resource_build.py` accepts this parent, the included `frozen-builder`, exact compiler/linker/supervisor paths, repository, and fresh output. Tool identities must satisfy `native-builder-lock.json`.

Primary source verification exited 137; the H build subsequently executed the complete source gate successfully. Component numerical results do not transfer to this new combined image. Full PyTorch replacement remains open.
