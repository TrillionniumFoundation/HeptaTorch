# Owner27 internal block-parameter projection

This package preserves the exact final4415 owner27 baseline and a conservative fixed-point deletion of 434 internal block parameters in 62 functions. All 116 function definitions and ABIs, 244 signatures, 1,651 blocks, 7,316 operations, ordered calls, reads, writes, checked traps, floating-point operations, branch conditions and returns are retained. Entry parameters, imports and exports are unchanged.

The independent verifier does not reuse liveness. It checks ordered typed parameter subsequences, every incoming-edge positional projection, unchanged operation bytes and the absence of deleted variables in remaining observations. Fourteen structural regressions include live backedges, dead cycles, retained call operands and rejected incorrect projections.

## Replay

```sh
python3 -I -B -S tools/current_runtime/ordinary_hia_owner27_dead_block_parameters_static_r46_v1/replay_local_static.py --output /tmp/r46-owner27-dead-parameters-result
```

Use an absent output directory. The standard-library CLI verifies all package members, replays the original transform and independent verifier, reconstructs the whole owner in both directions, checks the original 14 limits and recomputes both recorded ELF objects and every symbol measurement. It reads no external source tree and runs no compiler or executable image. The declared budget is 1,200 seconds and 4 GiB.

## Recorded isolated measurement

The fixed 729,088-byte compiler has SHA256 b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f. Two actual compilations retained the original 120-second child budget, 330-second outer budget, 4-GiB ceiling and stdin FIFO audit.

| Measure | Before | After | Difference |
| --- | ---: | ---: | ---: |
| Whole owner executable sections | 833882 | 802584 | -31298 bytes |
| Whole object | 954544 | 923240 | -31304 bytes |
| External relocations | 981 | 981 | 0 |
| Owner source | 633323 | 625387 | -7936 bytes |

The published graph-classification owner is a distinct source version. Its full body and exact differences to final4415 are retained; its old object is not this baseline. The original 82-source/14-client identity map is retained. Runtime and manifest are not regenerated. No linked-image reduction, full-source admission, full-cold, native, Torch, numerical, graph-GC or broader dtype/rank qualification is asserted.

Original terminal records use explicit public identity aliases. JSON integer tokens retain their original byte spelling. Pure HIA, transform, verifier, parser, structural tests and full ordered effects retain their original bytes. The initial preparation-only terminal-schema failure remains separate. The portable CLI does not repeat any compilation.
