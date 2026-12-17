# Inline Half/BFloat16 views: implemented paths and an exposed reduction defect

The exact 2776 native image refused the ten direct-view probes spanning Half and
BFloat16 at ranks 0 through 4. The 2794 HIA successor admits those probes by
extending the existing typed view, clone and backward admission paths. All nine
replaced function bodies remain available as complete aliases, the other 2767
parent functions remain byte-identical, and the composer verifies recovery of
the entire parent source, including bytes outside functions.

The 2794 lifecycle diagnostic then exposed a genuine unimplemented path: a
single zero-stride axis with three repeated elements. The 2803 HIA successor
adds a bounded reduction for this geometry. Its native program passed the full
new 216-case diagnostic: 648 backwards, 8964 protocol frames and 32400 complete
Owner observations representing 22497388416 logical bytes. The cases cover
scalar through rank-4 views, transpose and offset/overlap geometry, clone depths
1 through 3, retained gradients, early public view release, clearing gradients,
old public gradient references and final object release.

## Actual counterexample and acceptance state

An independent expanded population immediately found a numerical defect in
2803. For a Half view with shape `[5]`, stride `[0]` and offset 1, the first
backward seed has bits `[0x7bff, 0x0400, 0xfbff, 0x0400, 0x0400]`. The fixed
PyTorch reference returns `2^-14` at the aliased leaf position; 2803 returns
`2^-13`. The original complete Owner observations and wire streams confirm
this mismatch. PyTorch's ILP4 CPU reduction order differs from 2803's serial
F32 accumulation. The numerical defect remains a blocker in this revision.

The 216 pass is retained as evidence of that exact finite population. It is
not a qualification for the expanded 120-case population, arbitrary reduction
lengths, the separate original direct-view96 gate, or the full PyTorch rewrite.
The counterexample and all earlier harness and native failures are retained.
No default runtime or acceptance flag is promoted by this change.

## Exact images

| Image | Complete source SHA-256 | Native ELF SHA-256 |
| --- | --- | --- |
| 2776 parent | `89464148309c082426a4dea33832a6e63cb8c2cb9b3bb91290fc406f7b2f4ba2` | `6451b1a5da266abe0d9f5ca9ad16d08b9d0fb3922e7545151a3bb720567d49eb` |
| 2794 inline-view candidate | `62c7652c3ff86347f96cb66863eb98f3ffcca906134aac91d2cbfe0d01a62467` | `e929449697b0e633363b34f869e61f0ce28373397a87e4757a7fe7079553c518` |
| 2803 zero-axis candidate, numerical HOLD | `1f4b6091d11357827fc08a5d2d50da41eb735693830039b7aa46af4d3f7e6734` | `15c7cba8aa6a3b40fd2617940d8069926c57b444ba932922fc3d4392a0b7e687` |

These counts are internal HIA functions, not PyTorch operator completion
percentages. Each candidate was independently cold compiled into 54 objects
and linked by the fixed image16 native linker, with 55 completed native child
processes and complete input identities. Runtime evidence belongs only to its
exact ELF and explicit case population.

## Reproduction and originals

The two composers and their cold builders are under
`tools/current_runtime/typed_view_inline2776_v1` and
`tools/current_runtime/typed_view_zero2794_v1`. Both require their exact parent
source. The source checker, entire source inverse, stack checks, per-object
compilation receipts, full streams and link inputs remain in the Library cold
archives identified by the receipt JSON files in this report directory.

`tests/typed_inline_view216_v1/inline_view216.py` is the exact successful v4
diagnostic source. Run reference mode with the pinned PyTorch interpreter,
`ATEN_CPU_CAPABILITY=avx2`, one thread and a fresh output directory; run native
mode under `python -I -S -B` with the exact ELF and that complete reference.
The three loaded Torch members are pinned before and after. This finite
diagnostic does not claim verification of the full private reference prefix.

The independent unchanged 120-case diagnostic and its complete source inverse
are under `tests/typed_view_zero2794_stress_v1`. Its actual first failure and
counterexample reports are under `reports/typed_view_zero2794_stress_v1`.
The Library archives contain full reference rows, complete native transcripts,
all compressed complete Owner snapshots, process requests and terminal streams;
the small Git reports are indexes into those preserved originals.
