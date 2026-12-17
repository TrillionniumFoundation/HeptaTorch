# Typed two-terminal normal-API matrix

This independent finite matrix contains 24 cases: Half/BFloat16, rank 5/64, three shared-parent graph topologies and two complete public release orders. It uses only normal constructors, clone, as_strided, retain_grad, backward, gradient getters/clear and releases. Each case performs four backward calls over two terminals, keeps old gradients through clear/rebind and graph destruction, and checks every live Owner row and all 84 Tensor descriptor words. Remaining permanent descriptor-page allocations are distinguished from reclaimed Tensor resources.

The source is pinned to the root's new 2774 v11 HIA (54c4d79e8935aa9f1a5651445bf9029f44bf52649d8ebb65f18ecb1d835cd273) and ELF (09df019f4401129871105d48e243588ddd1f81839581029dc6a72237d5d4e1f6). All 53 units and 166 products from both actual cold builds are read before native execution. The original numeric100 transport module and protocol/client files remain byte-identical.

The whole original owner source remains included. Explicit counted adaptations admit only the newly supported clone base and its actual view children; the entire final Storage/Version/geometry/graph census and 84-word descriptor equation are unchanged. These are observer specializations, not additional HIA changes.

The numerical model computes bounded exact integer pullbacks from literal finite index maps. It is independent of HIA and does not execute Torch. No previous native or reference qualification is transferred. A separate actual fixed-Torch comparison remains outside this initial scope. Original failure records and unknown execution identities remain preserved.

`python3 -I -S -B preflight.py --source-manifest-sha256 SHA` performs only complete source/inverse/literal admission. `native.py --source-manifest-sha256 SHA --build COMPLETE_PAIRED_ROOT --output NEW_ROOT` executes the full matrix once. Pure raw replay is provided as a separate successor package without modifying this native source population.
