# Complete unsigned argument-wrapper boundary

The actual new a38b5f3397 source passed14 complete input-domain cells and22 complete symbolic leaves. These cover every unsigned opcode, position, dtype, rank and zero/nonzero lookup result. The existing descriptor and previous-handler calls remain effectful opaque boundaries with full unsigned return ranges.

All non-low-rank-dtype2 paths replay the entire old wrapper and require the same returned value and ordered effectful calls. Low-rank dtype2 delegates to the complete previous handler and never invokes the premature descriptor boundary. The six complete rank-reader functions remain byte-exact and read-only. Every undecided comparison is explored in both directions; no leaf is discarded.

Six behavioral controls were actually rejected: rank thresholds3 and5, an inclusive high-rank comparison, the wrong dtype selector, inverted initial lookup failure, and the entire old premature-descriptor wrapper. The controls execute the behavioral proof and are not rejected merely by a fixed wrapper hash.

The actual local worker exited0 and reread every complete input unchanged. The full proof includes the actual and original wrapper traces. This wrapper contract assumes the independently admitted descriptor/memory domain; complete argument/Owner equivalence and native regressions remain separate requirements.

Run `python3 -I -S -B worker.py` in this immutable directory to reproduce the proof and six controls. No native or Torch computation occurs in this source-domain check.
