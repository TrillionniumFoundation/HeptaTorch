# Unroll one existing HIA word reader

The complete body of `r43_local_getw_scan3920v1_27` now performs the same eight ordered byte loads directly after the unchanged `object_address` call. Its signature, effects and entry remain identical. `TRANSFORM.py` replaces exactly one complete function in the pinned runtime and its owner unit and verifies both whole-file inverses. The standalone `UNROLLED_READER.hepta` file is the complete function fragment consumed by that transform.

The owner already has 256 function signatures, so this component adds no function or import. It keeps 1626 blocks and increases value instructions from 8021 to 8086, below the original 8192 limit. The canonical `getw`, the other 31 forwarders, both clients, descriptor scanning and graph synchronization are unchanged.

## Actual finite HIA verification

The original 16,098-byte VM executes the complete renamed call closure without read primitives. All 186 original boundary cases remain, plus 16 truncated-buffer cases. The 202 cases produce 111 successful reads and 91 original range traps. All return values, exact error messages, whole memory hashes, ordered physical byte-read traces and remaining dynamic call counts agree. Five explicit faulty variants are detected. Root independently recomputed every ordered trace, every successful u64 value using integer arithmetic, and the exact removed loop-block count for successful and trapping paths.

The bounded component model completed with exit 0 in 0.468599159 wall seconds, using 0.403792816 CPU seconds in its checker. Its complete 224,904-byte proof is included. The portable default verifier independently replayed all 202 cases and five mutants and reproduced that entire proof byte for byte; its actual exit was 0.

Run from any checked-out copy:

```sh
python3 -I -S -B tools/current_runtime/query96_getw_unroll_r47_v1/VERIFY.py
```

`VERIFY.py` replays only the isolated component. Physical full SOURCE, all original 64/14 gates, cold compilation, stack/image bounds and native throughput still require separate actual runs. This component has no native performance qualification. It does not close the original 3043-case timeout.
