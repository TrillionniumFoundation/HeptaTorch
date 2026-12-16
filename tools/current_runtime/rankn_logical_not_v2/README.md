# Native logical_not, routing revision 2

The public request is `[60026, 1, 1, input, 0, 0, 0, 0]`. The result is an independent, canonical Bool tensor without a gradient function. Existing admitted F32 gradient inputs retain their graph, values, versions and ownership. Dtypes 0, 1, 2, 4, 5 and 6 use their original bit-level truth values; no dtype promotion or conversion occurs.

This package composes the exact 2547-function parent `021d62103c57c404f81f7de375fde2fb7507529412f1e1bae8fd4f3dcb8cb6cb` into the 2553-function source `4d78f900c395ba41c71514340b77cbcc75643e3715002a25ce60cc6ae5eaf37d`. The five new native functions and retained dispatcher alias are checked as complete bodies. All 2546 parent functions other than the public dispatcher remain unchanged; the complete inverse restores every parent byte.

The previously tested standalone candidate used 60025. Integration review found that the shared 2662-function runtime already assigns 60025 to `retain_grad`. That candidate was never registered or pushed as a logical_not route. Its complete original source, builds, 731-case reference/native records and full Owner replay are preserved in the original checkpoint. This revision changes exactly the public dispatcher opcode and response opcode. The inverse of those two constants restores the entire archived source `c0b79d6c92868ae17a6f85e909d997f14c9c5d0321bd21b2aea16444261915f1`. No numerical or ownership body changes in that routing revision.

The original source lock remains strict: all 295 parent dependencies and the two fixed partition-support functions must match. A common-runtime integration needs a separate explicit parent/dependency lock; this fixed-parent package does not silently accept an arbitrary successor.

```sh
python -I -S -B tools/current_runtime/rankn_logical_not_v2/build.py \
  --parent /absolute/path/to/2547/aggregate.hepta \
  --compiler /absolute/path/to/stack-module-compiler \
  --linker-image16 /absolute/path/to/generator-session-linker-image16 \
  --output /absolute/path/to/new-build
```

The builder cold-compiles every unit and links a fresh ELF with the fixed compiler and image16 linker. Source-only composition does not count as runtime qualification. Numerical qualification, source identities and preserved actual records are recorded separately under `tests/rankn_logical_not_v2`. The default runtime and full PyTorch contract registry are unchanged.
